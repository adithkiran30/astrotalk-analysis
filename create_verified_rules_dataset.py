import csv
import json
from pathlib import Path

OUTPUT_DIR = Path("data")
OUTPUT_DIR.mkdir(exist_ok=True)

# =========================================================
# VERIFIED RULES ONLY
# These are kept source-wise to avoid mixing books.
# =========================================================

RULES = [
    # -----------------------------------------------------
    # COMMON NUMEROLOGY REDUCTION RULE
    # -----------------------------------------------------
    {
        "source_book": "Common / Both",
        "rule_type": "calculation_rule",
        "key": "digit_reduction",
        "value": "Reduce multi-digit numbers by summing digits repeatedly until a single digit is obtained.",
        "notes": "Example: 25 -> 2+5 = 7"
    },
    {
        "source_book": "Common / Both",
        "rule_type": "calculation_rule",
        "key": "base_numbers",
        "value": "1,2,3,4,5,6,7,8,9",
        "notes": "Numerology operates on the basic numbers 1 to 9."
    },

    # -----------------------------------------------------
    # SCIENCE OF FORTUNE - NUMBER TO PLANET
    # -----------------------------------------------------
    {
        "source_book": "Science of Fortune",
        "rule_type": "number_to_planet",
        "key": "1",
        "value": "Sun",
        "notes": "Indian/South Indian style mapping"
    },
    {
        "source_book": "Science of Fortune",
        "rule_type": "number_to_planet",
        "key": "2",
        "value": "Moon",
        "notes": ""
    },
    {
        "source_book": "Science of Fortune",
        "rule_type": "number_to_planet",
        "key": "3",
        "value": "Jupiter",
        "notes": ""
    },
    {
        "source_book": "Science of Fortune",
        "rule_type": "number_to_planet",
        "key": "4",
        "value": "Rahu",
        "notes": "Important: differs from Cheiro"
    },
    {
        "source_book": "Science of Fortune",
        "rule_type": "number_to_planet",
        "key": "5",
        "value": "Mercury",
        "notes": ""
    },
    {
        "source_book": "Science of Fortune",
        "rule_type": "number_to_planet",
        "key": "6",
        "value": "Venus",
        "notes": ""
    },
    {
        "source_book": "Science of Fortune",
        "rule_type": "number_to_planet",
        "key": "7",
        "value": "Ketu",
        "notes": "Important: differs from Cheiro"
    },
    {
        "source_book": "Science of Fortune",
        "rule_type": "number_to_planet",
        "key": "8",
        "value": "Saturn",
        "notes": ""
    },
    {
        "source_book": "Science of Fortune",
        "rule_type": "number_to_planet",
        "key": "9",
        "value": "Mars",
        "notes": ""
    },

    # -----------------------------------------------------
    # CHEIRO - NUMBER TO PLANET
    # -----------------------------------------------------
    {
        "source_book": "Cheiro",
        "rule_type": "number_to_planet",
        "key": "1",
        "value": "Sun",
        "notes": "Western/Cheiro mapping"
    },
    {
        "source_book": "Cheiro",
        "rule_type": "number_to_planet",
        "key": "2",
        "value": "Moon",
        "notes": ""
    },
    {
        "source_book": "Cheiro",
        "rule_type": "number_to_planet",
        "key": "3",
        "value": "Jupiter",
        "notes": ""
    },
    {
        "source_book": "Cheiro",
        "rule_type": "number_to_planet",
        "key": "4",
        "value": "Uranus",
        "notes": "Important: differs from Science of Fortune"
    },
    {
        "source_book": "Cheiro",
        "rule_type": "number_to_planet",
        "key": "5",
        "value": "Mercury",
        "notes": ""
    },
    {
        "source_book": "Cheiro",
        "rule_type": "number_to_planet",
        "key": "6",
        "value": "Venus",
        "notes": ""
    },
    {
        "source_book": "Cheiro",
        "rule_type": "number_to_planet",
        "key": "7",
        "value": "Neptune",
        "notes": "Important: differs from Science of Fortune"
    },
    {
        "source_book": "Cheiro",
        "rule_type": "number_to_planet",
        "key": "8",
        "value": "Saturn",
        "notes": ""
    },
    {
        "source_book": "Cheiro",
        "rule_type": "number_to_planet",
        "key": "9",
        "value": "Mars",
        "notes": ""
    },

    # -----------------------------------------------------
    # CHEIRO - DAY TO NUMBER
    # -----------------------------------------------------
    {
        "source_book": "Cheiro",
        "rule_type": "day_to_number",
        "key": "Sunday",
        "value": "1",
        "notes": ""
    },
    {
        "source_book": "Cheiro",
        "rule_type": "day_to_number",
        "key": "Monday",
        "value": "2",
        "notes": ""
    },
    {
        "source_book": "Cheiro",
        "rule_type": "day_to_number",
        "key": "Tuesday",
        "value": "9",
        "notes": ""
    },
    {
        "source_book": "Cheiro",
        "rule_type": "day_to_number",
        "key": "Wednesday",
        "value": "5",
        "notes": ""
    },
    {
        "source_book": "Cheiro",
        "rule_type": "day_to_number",
        "key": "Thursday",
        "value": "3",
        "notes": ""
    },
    {
        "source_book": "Cheiro",
        "rule_type": "day_to_number",
        "key": "Friday",
        "value": "6",
        "notes": ""
    },
    {
        "source_book": "Cheiro",
        "rule_type": "day_to_number",
        "key": "Saturday",
        "value": "8",
        "notes": ""
    },

    # -----------------------------------------------------
    # BIRTH / DATE RULES
    # -----------------------------------------------------
    {
        "source_book": "Common / Both",
        "rule_type": "birth_rule",
        "key": "birth_number",
        "value": "Derived from the day of birth and reduced to a single digit.",
        "notes": "Example: 28 -> 2+8=10 -> 1"
    },
    {
        "source_book": "Common / Both",
        "rule_type": "birth_rule",
        "key": "destiny_number",
        "value": "Derived from the full date of birth by summing all digits and reducing to a single digit.",
        "notes": "Example: 30/08/2001 -> 3+0+0+8+2+0+0+1 = 14 -> 5"
    },

    # -----------------------------------------------------
    # NAME RULE PLACEHOLDER
    # -----------------------------------------------------
    {
        "source_book": "Project note",
        "rule_type": "caution",
        "key": "name_number_mapping",
        "value": "Do not finalize letter-to-number mapping unless verified against the specific system you choose to implement.",
        "notes": "Cheiro/Chaldean and Pythagorean systems differ."
    },

    # -----------------------------------------------------
    # SOURCE CONFLICT WARNINGS
    # -----------------------------------------------------
    {
        "source_book": "Conflict note",
        "rule_type": "source_conflict",
        "key": "4",
        "value": "Science of Fortune -> Rahu ; Cheiro -> Uranus",
        "notes": "Keep separate in the app."
    },
    {
        "source_book": "Conflict note",
        "rule_type": "source_conflict",
        "key": "7",
        "value": "Science of Fortune -> Ketu ; Cheiro -> Neptune",
        "notes": "Keep separate in the app."
    }
]


def write_csv(rules, filepath):
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["source_book", "rule_type", "key", "value", "notes"]
        )
        writer.writeheader()
        writer.writerows(rules)


def write_json(rules, filepath):
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(rules, f, indent=2, ensure_ascii=False)


def write_number_planet_wide_csv(rules, filepath):
    rows = []
    for r in rules:
        if r["rule_type"] == "number_to_planet":
            rows.append({
                "source_book": r["source_book"],
                "number": r["key"],
                "planet": r["value"],
                "notes": r["notes"]
            })

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["source_book", "number", "planet", "notes"]
        )
        writer.writeheader()
        writer.writerows(rows)


def main():
    write_csv(RULES, OUTPUT_DIR / "rules_dataset.csv")
    write_json(RULES, OUTPUT_DIR / "rules_dataset.json")
    write_number_planet_wide_csv(RULES, OUTPUT_DIR / "number_planet_dataset.csv")

    print("Created:")
    print(" - data/rules_dataset.csv")
    print(" - data/rules_dataset.json")
    print(" - data/number_planet_dataset.csv")


if __name__ == "__main__":
    main()