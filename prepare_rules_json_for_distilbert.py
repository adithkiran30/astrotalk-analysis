import json
from pathlib import Path

INPUT_JSON = Path("data/rules_dataset.json")
OUTPUT_JSON = Path("data/rules_text_label_dataset.json")

def build_text(row: dict) -> str:
    source_book = row.get("source_book", "")
    rule_type = row.get("rule_type", "")
    key = row.get("key", "")
    value = row.get("value", "")
    notes = row.get("notes", "")

    text = f"Source book: {source_book}. Rule type: {rule_type}. Key: {key}. Value: {value}. Notes: {notes}."
    return " ".join(text.split())

def main():
    if not INPUT_JSON.exists():
        raise FileNotFoundError(f"Input file not found: {INPUT_JSON}")

    with open(INPUT_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)

    records = []
    for row in data:
        text = build_text(row)
        label = row.get("rule_type", "unknown")

        records.append({
            "text": text,
            "label": label
        })

    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)

    print(f"Created {OUTPUT_JSON} with {len(records)} records.")

if __name__ == "__main__":
    main()