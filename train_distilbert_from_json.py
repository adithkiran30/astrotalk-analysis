import os
import json
import random
import numpy as np
import pandas as pd
import torch

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, precision_recall_fscore_support

from datasets import Dataset
from transformers import (
    DistilBertTokenizerFast,
    DistilBertForSequenceClassification,
    DataCollatorWithPadding,
    Trainer,
    TrainingArguments,
    set_seed,
)

# ==============================
# CONFIG
# ==============================
JSON_PATH = "data/rules_text_label_dataset.json"
MODEL_NAME = "distilbert-base-uncased"
OUTPUT_DIR = "model/distilbert_rules_classifier"

MAX_LENGTH = 128
TEST_SIZE = 0.2
RANDOM_STATE = 42
NUM_EPOCHS = 10
TRAIN_BATCH_SIZE = 8
EVAL_BATCH_SIZE = 8
LEARNING_RATE = 2e-5
WEIGHT_DECAY = 0.01
SEED = 42


def seed_everything(seed: int = 42):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    set_seed(seed)


def compute_metrics(eval_pred):
    logits, labels = eval_pred
    preds = np.argmax(logits, axis=-1)

    precision, recall, f1, _ = precision_recall_fscore_support(
        labels,
        preds,
        average="weighted",
        zero_division=0
    )
    acc = accuracy_score(labels, preds)

    return {
        "accuracy": acc,
        "precision_weighted": precision,
        "recall_weighted": recall,
        "f1_weighted": f1,
    }


def main():
    seed_everything(SEED)

    if not os.path.exists(JSON_PATH):
        raise FileNotFoundError(f"Dataset file not found: {JSON_PATH}")

    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    df = pd.DataFrame(data)

    if "text" not in df.columns or "label" not in df.columns:
        raise ValueError("JSON file must contain 'text' and 'label' fields.")

    df = df.dropna(subset=["text", "label"]).copy()
    df["text"] = df["text"].astype(str).str.strip()
    df["label"] = df["label"].astype(str).str.strip()
    df = df[(df["text"] != "") & (df["label"] != "")]
    df = df.drop_duplicates().reset_index(drop=True)

    if len(df) < 2:
        raise ValueError("Dataset must contain at least 2 valid rows after cleaning.")

    print(f"Loaded dataset with {len(df)} rows")
    print("\nOriginal label distribution:")
    print(df["label"].value_counts())

    label_counts = df["label"].value_counts()
    rare_labels = label_counts[label_counts < 2]

    if not rare_labels.empty:
        print("\nDropping labels with fewer than 2 samples:")
        print(rare_labels)

        df = df[df["label"].isin(label_counts[label_counts >= 2].index)].copy()
        df = df.reset_index(drop=True)

    if df.empty:
        raise ValueError("No data left after removing labels with fewer than 2 samples.")

    if df["label"].nunique() < 2:
        raise ValueError("Need at least 2 classes to train a classifier after filtering rare labels.")

    print(f"\nDataset size after filtering: {len(df)}")
    print("\nFiltered label distribution:")
    print(df["label"].value_counts())

    label_encoder = LabelEncoder()
    df["label_id"] = label_encoder.fit_transform(df["label"])

    id2label = {i: label for i, label in enumerate(label_encoder.classes_)}
    label2id = {label: i for i, label in id2label.items()}

    print("\nLabel mapping:")
    print(label2id)

    try:
        train_df, val_df = train_test_split(
            df,
            test_size=TEST_SIZE,
            stratify=df["label_id"],
            random_state=RANDOM_STATE,
        )
        print("\nUsing stratified split.")
    except ValueError as e:
        print(f"\nStratified split failed: {e}")
        print("Falling back to non-stratified split.")
        train_df, val_df = train_test_split(
            df,
            test_size=TEST_SIZE,
            random_state=RANDOM_STATE,
            shuffle=True,
        )

    if train_df.empty or val_df.empty:
        raise ValueError("Train or validation split is empty. Increase dataset size or adjust TEST_SIZE.")

    train_ds = Dataset.from_pandas(train_df[["text", "label_id"]], preserve_index=False)
    val_ds = Dataset.from_pandas(val_df[["text", "label_id"]], preserve_index=False)

    tokenizer = DistilBertTokenizerFast.from_pretrained(MODEL_NAME)

    def tokenize_function(batch):
        return tokenizer(
            batch["text"],
            truncation=True,
            max_length=MAX_LENGTH,
        )

    train_ds = train_ds.map(tokenize_function, batched=True)
    val_ds = val_ds.map(tokenize_function, batched=True)

    train_ds = train_ds.rename_column("label_id", "labels")
    val_ds = val_ds.rename_column("label_id", "labels")

    train_ds.set_format(type="torch", columns=["input_ids", "attention_mask", "labels"])
    val_ds.set_format(type="torch", columns=["input_ids", "attention_mask", "labels"])

    model = DistilBertForSequenceClassification.from_pretrained(
        MODEL_NAME,
        num_labels=len(label_encoder.classes_),
        id2label=id2label,
        label2id=label2id,
    )

    data_collator = DataCollatorWithPadding(tokenizer=tokenizer)

    training_args = TrainingArguments(
        output_dir=OUTPUT_DIR,
        eval_strategy="epoch",
        save_strategy="epoch",
        logging_strategy="epoch",
        learning_rate=LEARNING_RATE,
        per_device_train_batch_size=TRAIN_BATCH_SIZE,
        per_device_eval_batch_size=EVAL_BATCH_SIZE,
        num_train_epochs=NUM_EPOCHS,
        weight_decay=WEIGHT_DECAY,
        load_best_model_at_end=True,
        metric_for_best_model="f1_weighted",
        greater_is_better=True,
        save_total_limit=2,
        report_to="none",
        fp16=torch.cuda.is_available(),
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_ds,
        eval_dataset=val_ds,
        processing_class=tokenizer,
        data_collator=data_collator,
        compute_metrics=compute_metrics,
    )

    print("\nStarting training...\n")
    trainer.train()

    print("\nEvaluating best model...\n")
    metrics = trainer.evaluate()
    for k, v in metrics.items():
        print(f"{k}: {v}")

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    trainer.save_model(OUTPUT_DIR)
    tokenizer.save_pretrained(OUTPUT_DIR)

    with open(os.path.join(OUTPUT_DIR, "label_mapping.json"), "w", encoding="utf-8") as f:
        json.dump(
            {
                "id2label": {str(k): v for k, v in id2label.items()},
                "label2id": label2id,
            },
            f,
            indent=2,
            ensure_ascii=False,
        )

    print(f"\nSaved model to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()