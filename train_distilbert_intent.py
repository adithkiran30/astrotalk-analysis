import os
import json
import random
import numpy as np
import pandas as pd
import torch

from datasets import Dataset
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, precision_recall_fscore_support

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
CSV_PATH = "backend/data/astrology_intent_dataset.csv"
MODEL_NAME = "distilbert-base-uncased"
OUTPUT_DIR = "backend/models/astrology_distilbert"
MAX_LENGTH = 128
TEST_SIZE = 0.2
RANDOM_STATE = 42
NUM_EPOCHS = 6
TRAIN_BATCH_SIZE = 8
EVAL_BATCH_SIZE = 8
LEARNING_RATE = 2e-5
WEIGHT_DECAY = 0.01
SEED = 42

# ==============================
# REPRODUCIBILITY
# ==============================
def seed_everything(seed: int = 42):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    set_seed(seed)

seed_everything(SEED)

# ==============================
# LOAD DATA
# ==============================
if not os.path.exists(CSV_PATH):
    raise FileNotFoundError(f"Dataset not found: {CSV_PATH}")

df = pd.read_csv(CSV_PATH)

required_cols = {"text", "label"}
if not required_cols.issubset(df.columns):
    raise ValueError(f"CSV must contain columns: {required_cols}")

df = df.dropna(subset=["text", "label"]).copy()
df["text"] = df["text"].astype(str).str.strip()
df["label"] = df["label"].astype(str).str.strip()
df = df[(df["text"] != "") & (df["label"] != "")]
df = df.drop_duplicates().reset_index(drop=True)

print(f"Loaded dataset with {len(df)} rows")
print("\nLabel distribution:")
print(df["label"].value_counts())

# ==============================
# ENCODE LABELS
# ==============================
label_encoder = LabelEncoder()
df["label_id"] = label_encoder.fit_transform(df["label"])

id2label = {i: label for i, label in enumerate(label_encoder.classes_)}
label2id = {label: i for i, label in id2label.items()}

print("\nLabel mapping:")
print(label2id)

# ==============================
# TRAIN / VALID SPLIT
# ==============================
train_df, val_df = train_test_split(
    df,
    test_size=TEST_SIZE,
    stratify=df["label_id"],
    random_state=RANDOM_STATE,
)

print(f"\nTrain size: {len(train_df)}")
print(f"Validation size: {len(val_df)}")

train_ds = Dataset.from_pandas(train_df[["text", "label_id"]], preserve_index=False)
val_ds = Dataset.from_pandas(val_df[["text", "label_id"]], preserve_index=False)

# ==============================
# TOKENIZER
# ==============================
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

columns_to_return = ["input_ids", "attention_mask", "labels"]
train_ds.set_format(type="torch", columns=columns_to_return)
val_ds.set_format(type="torch", columns=columns_to_return)

# ==============================
# MODEL
# ==============================
model = DistilBertForSequenceClassification.from_pretrained(
    MODEL_NAME,
    num_labels=len(label_encoder.classes_),
    id2label=id2label,
    label2id=label2id,
)

data_collator = DataCollatorWithPadding(tokenizer=tokenizer)

# ==============================
# METRICS
# ==============================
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

# ==============================
# TRAINING ARGS
# ==============================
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

# ==============================
# TRAINER
# ==============================
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_ds,
    eval_dataset=val_ds,
    tokenizer=tokenizer,
    data_collator=data_collator,
    compute_metrics=compute_metrics,
)

# ==============================
# TRAIN
# ==============================
print("\nStarting training...\n")
trainer.train()

# ==============================
# EVALUATE
# ==============================
print("\nEvaluating best model...\n")
metrics = trainer.evaluate()
print("Evaluation metrics:")
for k, v in metrics.items():
    print(f"{k}: {v}")

# ==============================
# SAVE MODEL + TOKENIZER + LABEL MAP
# ==============================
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

print(f"\nModel saved to: {OUTPUT_DIR}")
print("Saved files:")
print("- model weights/config")
print("- tokenizer files")
print("- label_mapping.json")