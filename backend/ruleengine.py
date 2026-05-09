import re
import unicodedata
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional


# =========================================================
# 1. SOURCE-SPECIFIC PLANET MAPS
# =========================================================

# Science of Fortune / South Indian style
SOUTH_INDIAN_PLANET_MAP = {
    1: "Sun",
    2: "Moon",
    3: "Jupiter",
    4: "Rahu",
    5: "Mercury",
    6: "Venus",
    7: "Ketu",
    8: "Saturn",
    9: "Mars"
}

# Cheiro / Western style
CHEIRO_PLANET_MAP = {
    1: "Sun",
    2: "Moon",
    3: "Jupiter",
    4: "Uranus",
    5: "Mercury",
    6: "Venus",
    7: "Neptune",
    8: "Saturn",
    9: "Mars"
}

# Default runtime mapping = South Indian
PLANET_MAP = SOUTH_INDIAN_PLANET_MAP

DAY_MAP = {
    1: "Sunday",
    2: "Monday",
    3: "Thursday",
    4: "Saturday",
    5: "Wednesday",
    6: "Friday",
    7: "Monday",
    8: "Saturday",
    9: "Tuesday"
}

# =========================================================
# 2. ORIGINAL TRAIT RULES
# =========================================================

NUMBER_TRAITS = {
    1: {
        "traits": ["leadership", "independence", "confidence"],
        "strengths": ["initiative", "ambition", "self-drive"],
        "weaknesses": ["ego", "stubbornness", "impatience"],
        "career": ["management", "entrepreneurship", "administration"]
    },
    2: {
        "traits": ["sensitive", "cooperative", "emotional"],
        "strengths": ["diplomacy", "intuition", "peace-making"],
        "weaknesses": ["overthinking", "mood swings", "dependency"],
        "career": ["counselling", "hospitality", "design support"]
    },
    3: {
        "traits": ["creative", "expressive", "optimistic"],
        "strengths": ["communication", "ideas", "teaching"],
        "weaknesses": ["scattered focus", "showiness", "inconsistency"],
        "career": ["teaching", "writing", "media", "public speaking"]
    },
    4: {
        "traits": ["unconventional", "disciplined", "systematic"],
        "strengths": ["hard work", "planning", "original thinking"],
        "weaknesses": ["rigidity", "rebellion", "emotional distance"],
        "career": ["operations", "engineering support", "research", "systems work"]
    },
    5: {
        "traits": ["adaptable", "communicative", "curious"],
        "strengths": ["networking", "quick learning", "travel mindset"],
        "weaknesses": ["restlessness", "impulsiveness", "lack of routine"],
        "career": ["sales", "marketing", "communication", "analytics support"]
    },
    6: {
        "traits": ["caring", "harmonious", "responsible"],
        "strengths": ["relationship building", "aesthetics", "support"],
        "weaknesses": ["over-attachment", "people-pleasing", "worry"],
        "career": ["arts", "beauty", "teaching", "service industries"]
    },
    7: {
        "traits": ["spiritual", "analytical", "introspective"],
        "strengths": ["research", "depth", "observation"],
        "weaknesses": ["isolation", "detachment", "skepticism"],
        "career": ["research", "mysticism", "analysis", "writing"]
    },
    8: {
        "traits": ["serious", "powerful", "enduring"],
        "strengths": ["discipline", "responsibility", "long-term focus"],
        "weaknesses": ["delay", "pessimism", "heaviness"],
        "career": ["law", "administration", "finance operations", "government-related work"]
    },
    9: {
        "traits": ["energetic", "courageous", "action-oriented"],
        "strengths": ["bravery", "drive", "fighting spirit"],
        "weaknesses": ["anger", "aggression", "impatience"],
        "career": ["defence", "sports", "leadership", "emergency response"]
    }
}

COMPATIBILITY_MAP = {
    1: [1, 3, 5, 9],
    2: [2, 4, 6, 7],
    3: [1, 3, 6, 9],
    4: [2, 4, 7, 8],
    5: [1, 5, 6],
    6: [2, 3, 5, 6, 7, 9],
    7: [2, 4, 6, 7],
    8: [4, 6, 8],
    9: [1, 3, 6, 9]
}

REMEDIES = {
    1: ["Wake up early", "Use gold/yellow tones carefully", "Take initiative with discipline"],
    2: ["Maintain emotional balance", "Spend time near water", "Practice meditation"],
    3: ["Teach or share knowledge", "Stay optimistic but structured", "Strengthen Jupiter through learning"],
    4: ["Follow routine", "Avoid sudden risky decisions", "Ground yourself through discipline"],
    5: ["Control impulsive speech", "Focus on communication skills", "Avoid over-scattering energy"],
    6: ["Maintain harmony in relationships", "Use beauty/art positively", "Avoid over-attachment"],
    7: ["Meditate regularly", "Spend time in reflection", "Use intuition with practicality"],
    8: ["Be patient with delays", "Work steadily", "Respect commitments and time"],
    9: ["Control anger", "Channel energy into exercise", "Take action with patience"]
}

# =========================================================
# 3. SOUTH INDIAN / VEDIC EXTENSIONS
# =========================================================

GRAHA_PROPERTIES = {
    1: {"guna": "satvic", "energy_type": "leadership"},
    2: {"guna": "satvic", "energy_type": "emotional"},
    3: {"guna": "satvic", "energy_type": "wisdom"},
    4: {"guna": "tamasic", "energy_type": "unconventional"},
    5: {"guna": "rajasic", "energy_type": "dynamic"},
    6: {"guna": "rajasic", "energy_type": "comfort"},
    7: {"guna": "spiritual", "energy_type": "detachment"},
    8: {"guna": "tamasic", "energy_type": "karma"},
    9: {"guna": "rajasic", "energy_type": "action"}
}

NUMBER_GROUPS = {
    "spiritual": [1, 3, 9],
    "emotional": [2, 5, 6],
    "material": [4, 7, 8]
}

KARMIC_RULES = {
    4: "Rahu influence indicates sudden changes, unconventional paths, and karmic challenges.",
    7: "Ketu influence indicates detachment, spiritual growth, and inner transformation."
}

PLANET_NATURE = {
    "Sun": "positive",
    "Moon": "positive",
    "Jupiter": "very positive",
    "Venus": "positive",
    "Mercury": "neutral",
    "Mars": "aggressive",
    "Saturn": "challenging",
    "Rahu": "karmic",
    "Ketu": "spiritual",
    "Uranus": "unconventional",
    "Neptune": "mystical"
}

SHADOW_PLANET_NOTE = (
    "Rahu and Ketu are shadow planets representing karmic nodes and deeper life lessons."
)

RAHU_KALAM = {
    "Monday": "07:30-09:00",
    "Tuesday": "15:00-16:30",
    "Wednesday": "12:00-13:30",
    "Thursday": "13:30-15:00",
    "Friday": "10:30-12:00",
    "Saturday": "09:00-10:30",
    "Sunday": "16:30-18:00",
}

LIFE_PHASE_RULE = {
    "birth_number": "Represents early life, personality and instincts.",
    "destiny_number": "Represents long-term life path and outcomes."
}

# Pythagorean-style mapping kept from your old code
LETTER_TO_NUMBER = {
    **dict.fromkeys(list("AJS"), 1),
    **dict.fromkeys(list("BKT"), 2),
    **dict.fromkeys(list("CLU"), 3),
    **dict.fromkeys(list("DMV"), 4),
    **dict.fromkeys(list("ENW"), 5),
    **dict.fromkeys(list("FOX"), 6),
    **dict.fromkeys(list("GPY"), 7),
    **dict.fromkeys(list("HQZ"), 8),
    **dict.fromkeys(list("IR"), 9),
}


# =========================================================
# 4. DATA CLASS
# =========================================================

@dataclass
class PersonInput:
    raw_text: str
    name: Optional[str] = None
    dob: Optional[str] = None
    mobile: Optional[str] = None


# =========================================================
# 5. TEXT PREPROCESSING
# =========================================================

def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = text.lower().strip()
    text = re.sub(r"[\n\r\t]+", " ", text)
    text = re.sub(r"[^a-z0-9/:\-+ ]+", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


def clean_name(name: str) -> str:
    name = unicodedata.normalize("NFKD", name)
    name = name.encode("ascii", "ignore").decode("ascii")
    name = re.sub(r"[^A-Za-z ]+", "", name)
    name = re.sub(r"\s+", " ", name).strip()
    return name.title()


def clean_mobile(mobile: str) -> str:
    digits = re.sub(r"\D", "", mobile)
    if len(digits) > 10:
        digits = digits[-10:]
    return digits


def normalize_dob(dob: str) -> Optional[str]:
    dob = dob.strip().replace(".", "/").replace("-", "/")
    match = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})$", dob)
    if not match:
        return None

    dd, mm, yyyy = match.groups()
    return f"{dd.zfill(2)}/{mm.zfill(2)}/{yyyy}"


def extract_personal_info(text: str) -> PersonInput:
    raw = text
    text = normalize_text(text)

    dob_match = re.search(r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{4})\b", text)
    dob = normalize_dob(dob_match.group(1)) if dob_match else None

    mobile_match = re.search(r"(\+?\d[\d\s\-]{8,15}\d)", text)
    mobile = clean_mobile(mobile_match.group(1)) if mobile_match else None
    if mobile and len(mobile) < 10:
        mobile = None

    name = None
    patterns = [
        r"(?:my name is|name is)\s+([a-z ]{2,50})",
        r"(?:i am|i'm)\s+([a-z ]{2,50})",
        r"(?:name)\s*[:\-]\s*([a-z ]{2,50})"
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            candidate = match.group(1).strip()
            candidate = re.split(r"\b(?:dob|date of birth|birth|mobile|phone|number)\b", candidate)[0].strip()
            candidate = clean_name(candidate)
            if candidate:
                name = candidate
                break

    return PersonInput(raw_text=raw, name=name, dob=dob, mobile=mobile)


# =========================================================
# 6. NUMEROLOGY UTILITIES
# =========================================================

def reduce_to_single_digit(n: int, keep_master: bool = False) -> int:
    if n <= 0:
        return 0

    while n > 9:
        if keep_master and n in (11, 22, 33):
            return n
        n = sum(int(d) for d in str(n))
    return n


def sum_digits(s: str) -> int:
    return sum(int(ch) for ch in s if ch.isdigit())


def get_birth_number(dob: str) -> Optional[int]:
    if not dob:
        return None
    day = int(dob.split("/")[0])
    return reduce_to_single_digit(day)


def get_destiny_number(dob: str) -> Optional[int]:
    if not dob:
        return None
    total = sum_digits(dob)
    return reduce_to_single_digit(total)


def get_name_number(name: str) -> Optional[int]:
    if not name:
        return None

    total = 0
    for ch in name.upper():
        if ch in LETTER_TO_NUMBER:
            total += LETTER_TO_NUMBER[ch]

    return reduce_to_single_digit(total) if total > 0 else None


def get_mobile_number(mobile: str) -> Optional[int]:
    if not mobile:
        return None
    return reduce_to_single_digit(sum_digits(mobile))


def get_number_group(number: Optional[int]) -> str:
    if not number:
        return "unknown"

    for group_name, numbers in NUMBER_GROUPS.items():
        if number in numbers:
            return group_name
    return "unknown"


# =========================================================
# 7. RULE ENGINE
# =========================================================

class AstrologyRuleEngine:
    def __init__(self, source_mode: str = "south_indian"):
        self.source_mode = source_mode

        if source_mode == "cheiro":
            self.planet_map = CHEIRO_PLANET_MAP
        else:
            self.planet_map = SOUTH_INDIAN_PLANET_MAP

        self.alt_planet_map = CHEIRO_PLANET_MAP if source_mode == "south_indian" else SOUTH_INDIAN_PLANET_MAP
        self.day_map = DAY_MAP
        self.traits_map = NUMBER_TRAITS
        self.compatibility_map = COMPATIBILITY_MAP
        self.remedies = REMEDIES

    def classify(self, person: PersonInput) -> Dict:
        birth_no = get_birth_number(person.dob) if person.dob else None
        destiny_no = get_destiny_number(person.dob) if person.dob else None
        name_no = get_name_number(person.name) if person.name else None
        mobile_no = get_mobile_number(person.mobile) if person.mobile else None

        primary_no = self.choose_primary_number(
            birth_no=birth_no,
            destiny_no=destiny_no,
            name_no=name_no,
            mobile_no=mobile_no
        )

        result = {
            "input": asdict(person),
            "numbers": {
                "birth_number": birth_no,
                "destiny_number": destiny_no,
                "name_number": name_no,
                "mobile_number": mobile_no,
                "primary_number": primary_no
            },
            "classification": self.build_profile(primary_no, birth_no, destiny_no, name_no)
        }
        return result

    def choose_primary_number(
        self,
        birth_no: Optional[int],
        destiny_no: Optional[int],
        name_no: Optional[int],
        mobile_no: Optional[int]
    ) -> Optional[int]:
        return birth_no or destiny_no or name_no or mobile_no

    def build_profile(
        self,
        primary_no: Optional[int],
        birth_no: Optional[int],
        destiny_no: Optional[int],
        name_no: Optional[int]
    ) -> Dict:
        if not primary_no:
            return {"message": "Not enough input to classify."}

        base = self.traits_map.get(primary_no, {})
        planet = self.planet_map.get(primary_no)
        alt_planet = self.alt_planet_map.get(primary_no)
        lucky_day = self.day_map.get(primary_no)
        compatible = self.compatibility_map.get(primary_no, [])
        remedies = self.remedies.get(primary_no, [])
        graha = GRAHA_PROPERTIES.get(primary_no, {})
        number_group = get_number_group(primary_no)
        planet_nature = PLANET_NATURE.get(planet, "unknown")
        karmic_note = KARMIC_RULES.get(primary_no, "")
        rahu_kalam = RAHU_KALAM.get(lucky_day, "Not available")

        suggestions = self.generate_suggestions(primary_no, birth_no, destiny_no, name_no)

        return {
            "source_mode": self.source_mode,
            "planet": planet,
            "alternate_planet_reference": alt_planet,
            "lucky_day": lucky_day,
            "rahu_kalam_on_lucky_day": rahu_kalam,
            "compatible_numbers": compatible,
            "traits": base.get("traits", []),
            "strengths": base.get("strengths", []),
            "weaknesses": base.get("weaknesses", []),
            "career_indications": base.get("career", []),
            "remedies": remedies,
            "personalized_suggestions": suggestions,
            "number_group": number_group,
            "graha_guna": graha.get("guna", "unknown"),
            "graha_energy_type": graha.get("energy_type", "unknown"),
            "planet_nature": planet_nature,
            "karmic_note": karmic_note,
            "shadow_planet_note": SHADOW_PLANET_NOTE if primary_no in (4, 7) else "",
            "life_phase_birth_rule": LIFE_PHASE_RULE["birth_number"],
            "life_phase_destiny_rule": LIFE_PHASE_RULE["destiny_number"],
        }

    def generate_suggestions(
        self,
        primary_no: int,
        birth_no: Optional[int],
        destiny_no: Optional[int],
        name_no: Optional[int]
    ) -> List[str]:
        suggestions = []

        if birth_no and name_no and birth_no != name_no:
            suggestions.append(
                f"Your birth number ({birth_no}) and name number ({name_no}) differ, so identity and outward expression may not always match."
            )

        if birth_no and destiny_no and birth_no == destiny_no:
            suggestions.append(
                f"Birth number and destiny number both align to {birth_no}, which strengthens your core vibration."
            )

        if primary_no == 4:
            suggestions.append("Rahu influence may indicate unconventional paths, sudden changes, and non-traditional thinking.")
        elif primary_no == 7:
            suggestions.append("Ketu influence may indicate introspection, spirituality, detachment, and deep thinking.")
        elif primary_no == 8:
            suggestions.append("Saturn influence may bring responsibility, delays, discipline, and karmic lessons.")
        elif primary_no == 9:
            suggestions.append("Mars influence may give energy and courage, but anger management becomes important.")

        if primary_no in (1, 3, 5):
            suggestions.append("You may do well in roles requiring initiative, communication, or visibility.")
        elif primary_no in (2, 6):
            suggestions.append("Relationships, emotional intelligence, and harmony play a major role in your growth.")
        elif primary_no in (4, 7, 8):
            suggestions.append("Your progress may come through discipline, depth, patience, and non-conventional learning.")

        if primary_no in NUMBER_GROUPS["spiritual"]:
            suggestions.append("Your number belongs to the spiritual group and supports meaning, higher learning, or inner development.")
        elif primary_no in NUMBER_GROUPS["emotional"]:
            suggestions.append("Your number belongs to the emotional group and emphasizes relationships, communication, and feelings.")
        elif primary_no in NUMBER_GROUPS["material"]:
            suggestions.append("Your number belongs to the material group and emphasizes karma, effort, structure, and worldly lessons.")

        return suggestions


# =========================================================
# 8. PRETTY OUTPUT
# =========================================================

def format_report(result: Dict) -> str:
    cls = result["classification"]
    nums = result["numbers"]
    inp = result["input"]

    if "message" in cls:
        return cls["message"]

    lines = []
    lines.append("=== ASTROLOGY / NUMEROLOGY RULE REPORT ===")
    lines.append(f"Name: {inp.get('name')}")
    lines.append(f"DOB: {inp.get('dob')}")
    lines.append(f"Mobile: {inp.get('mobile')}")
    lines.append("")
    lines.append(f"Birth Number   : {nums['birth_number']}")
    lines.append(f"Destiny Number : {nums['destiny_number']}")
    lines.append(f"Name Number    : {nums['name_number']}")
    lines.append(f"Mobile Number  : {nums['mobile_number']}")
    lines.append(f"Primary Number : {nums['primary_number']}")
    lines.append("")
    lines.append(f"Planet         : {cls['planet']}")
    lines.append(f"Alt Planet Ref : {cls['alternate_planet_reference']}")
    lines.append(f"Lucky Day      : {cls['lucky_day']}")
    lines.append(f"Rahu Kalam     : {cls['rahu_kalam_on_lucky_day']}")
    lines.append(f"Group          : {cls['number_group']}")
    lines.append(f"Guna           : {cls['graha_guna']}")
    lines.append(f"Planet Nature  : {cls['planet_nature']}")
    lines.append(f"Compatible Nos : {cls['compatible_numbers']}")
    lines.append("")
    lines.append("Traits          : " + ", ".join(cls["traits"]))
    lines.append("Strengths       : " + ", ".join(cls["strengths"]))
    lines.append("Weaknesses      : " + ", ".join(cls["weaknesses"]))
    lines.append("Career Hints    : " + ", ".join(cls["career_indications"]))
    lines.append("")

    if cls["karmic_note"]:
        lines.append("Karmic Note:")
        lines.append(f" - {cls['karmic_note']}")
        lines.append("")

    if cls["shadow_planet_note"]:
        lines.append("Shadow Planet Note:")
        lines.append(f" - {cls['shadow_planet_note']}")
        lines.append("")

    lines.append("Remedies:")
    for r in cls["remedies"]:
        lines.append(f" - {r}")

    lines.append("")
    lines.append("Personalized Suggestions:")
    for s in cls["personalized_suggestions"]:
        lines.append(f" - {s}")

    return "\n".join(lines)


# =========================================================
# 9. END-TO-END PIPELINE
# =========================================================

def analyze_text(text: str, source_mode: str = "south_indian") -> Dict:
    person = extract_personal_info(text)
    engine = AstrologyRuleEngine(source_mode=source_mode)
    return engine.classify(person)


# =========================================================
# 10. EXAMPLE USAGE
# =========================================================

if __name__ == "__main__":
    sample = "My name is Adith Kiran, DOB 30/08/2001, mobile 9876543210"
    result = analyze_text(sample)
    print(format_report(result))