from datetime import datetime, date
from typing import Dict, List, Optional

from ruleengine import (
    PersonInput,
    AstrologyRuleEngine,
    clean_name,
    clean_mobile,
    normalize_dob,
    get_birth_number,
    get_destiny_number,
    get_name_number,
    get_mobile_number,
)

WEEKDAY_PLANET = {
    "Monday": "Moon",
    "Tuesday": "Mars",
    "Wednesday": "Mercury",
    "Thursday": "Jupiter",
    "Friday": "Venus",
    "Saturday": "Saturn",
    "Sunday": "Sun",
}

WEEKLY_THEMES = {
    1: ("Initiative", "A week for taking action, starting tasks, and showing leadership."),
    2: ("Balance", "A week to focus on emotions, patience, and relationships."),
    3: ("Growth", "A week for learning, communication, and creative expression."),
    4: ("Discipline", "A week for structure, routine, and organized work."),
    5: ("Movement", "A week of change, flexibility, and communication."),
    6: ("Harmony", "A week for family, comfort, and responsibility."),
    7: ("Reflection", "A week for introspection, analysis, and spiritual depth."),
    8: ("Effort", "A week of responsibility, delayed rewards, and steady progress."),
    9: ("Completion", "A week for closure, decisions, and strong action."),
}


def parse_time_bucket(time_of_birth: Optional[str]) -> str:
    if not time_of_birth:
        return "Unknown"

    try:
        hour, minute = map(int, time_of_birth.split(":"))
        total = hour * 60 + minute
    except Exception:
        return "Unknown"

    if 4 * 60 <= total <= 9 * 60 + 59:
        return "Morning birth"
    if 10 * 60 <= total <= 15 * 60 + 59:
        return "Afternoon birth"
    if 16 * 60 <= total <= 20 * 60 + 59:
        return "Evening birth"
    return "Night birth"


def get_zodiac_sign(dob: Optional[str]) -> str:
    if not dob:
        return "Unknown"

    try:
        dd, mm, yyyy = dob.split("/")
        day = int(dd)
        month = int(mm)
    except Exception:
        return "Unknown"

    zodiac_ranges = [
        ((3, 21), (4, 19), "Aries"),
        ((4, 20), (5, 20), "Taurus"),
        ((5, 21), (6, 20), "Gemini"),
        ((6, 21), (7, 22), "Cancer"),
        ((7, 23), (8, 22), "Leo"),
        ((8, 23), (9, 22), "Virgo"),
        ((9, 23), (10, 22), "Libra"),
        ((10, 23), (11, 21), "Scorpio"),
        ((11, 22), (12, 21), "Sagittarius"),
        ((12, 22), (1, 19), "Capricorn"),
        ((1, 20), (2, 18), "Aquarius"),
        ((2, 19), (3, 20), "Pisces"),
    ]

    for start, end, sign in zodiac_ranges:
        sm, sd = start
        em, ed = end

        if sm <= em:
            if (month == sm and day >= sd) or (month == em and day <= ed) or (sm < month < em):
                return sign
        else:
            if (month == sm and day >= sd) or (month == em and day <= ed) or (month > sm or month < em):
                return sign

    return "Unknown"


def get_today_astrology_message(today_obj: date) -> Dict:
    weekday = today_obj.strftime("%A")
    planet = WEEKDAY_PLANET.get(weekday, "Unknown")

    messages = {
        "Monday": "Today supports emotional balance, intuition, and calm communication.",
        "Tuesday": "Today supports courage, action, and decisive effort.",
        "Wednesday": "Today supports communication, learning, and adaptability.",
        "Thursday": "Today supports knowledge, planning, and growth.",
        "Friday": "Today supports harmony, comfort, relationships, and aesthetics.",
        "Saturday": "Today supports patience, discipline, and long-term thinking.",
        "Sunday": "Today supports visibility, confidence, and leadership."
    }

    return {
        "today_day": weekday,
        "today_planet": planet,
        "today_message": messages.get(weekday, "General energetic day.")
    }


def name_change_suggestion(birth_no: Optional[int], destiny_no: Optional[int], name_no: Optional[int]) -> str:
    if not name_no:
        return "Name number could not be calculated, so no name-change suggestion is available."

    if name_no == birth_no or name_no == destiny_no:
        return "Your name number is aligned with your core numbers. No immediate name change is suggested."

    return (
        "Your name number is not strongly aligned with your core numerology numbers. "
        "A spelling correction or numerology review may be considered."
    )


def phone_change_suggestion(primary_no: Optional[int], mobile_no: Optional[int], compatible_numbers: List[int]) -> str:
    if not mobile_no:
        return "Phone number vibration could not be calculated."

    if primary_no and mobile_no == primary_no:
        return "Your phone number vibration is strongly aligned with your primary number."

    if mobile_no in compatible_numbers:
        return "Your phone number vibration is reasonably supportive of your core numerology pattern."

    return (
        "Your phone number vibration may not fully support your core number. "
        "If you have flexibility, you may consider a more favorable number combination."
    )


def build_four_week_prediction(primary_no: Optional[int], today_obj: date) -> List[Dict]:
    if not primary_no:
        return []

    base_week = today_obj.isocalendar().week
    results = []

    for i in range(4):
        weekly_no = ((base_week + primary_no + i - 1) % 9) + 1
        theme, prediction = WEEKLY_THEMES[weekly_no]
        results.append({
            "week": i + 1,
            "number": weekly_no,
            "theme": theme,
            "prediction": prediction,
        })

    return results


def numerology_summary_text(primary_no: Optional[int], planet: Optional[str], traits: List[str]) -> str:
    if not primary_no:
        return "Not enough numerology data to create a summary."

    traits_text = ", ".join(traits[:3]) if traits else "general numerology traits"
    return (
        f"Your primary numerology vibration is {primary_no}, associated with {planet}. "
        f"This suggests themes such as {traits_text}."
    )


def simple_astrology_summary(dob: Optional[str], time_of_birth: Optional[str], today_obj: date) -> Dict:
    zodiac = get_zodiac_sign(dob)
    bucket = parse_time_bucket(time_of_birth)
    today_info = get_today_astrology_message(today_obj)

    sign_messages = {
        "Aries": "Aries energy supports courage and initiative.",
        "Taurus": "Taurus energy supports patience, stability, and comfort.",
        "Gemini": "Gemini energy supports communication and quick thinking.",
        "Cancer": "Cancer energy supports emotion, care, and intuition.",
        "Leo": "Leo energy supports confidence, creativity, and visibility.",
        "Virgo": "Virgo energy supports order, analysis, and improvement.",
        "Libra": "Libra energy supports harmony, relationships, and balance.",
        "Scorpio": "Scorpio energy supports intensity, depth, and focus.",
        "Sagittarius": "Sagittarius energy supports learning, freedom, and exploration.",
        "Capricorn": "Capricorn energy supports ambition, responsibility, and structure.",
        "Aquarius": "Aquarius energy supports innovation and unconventional thinking.",
        "Pisces": "Pisces energy supports intuition, imagination, and sensitivity.",
        "Unknown": "Birth sign could not be determined.",
    }

    return {
        "zodiac_sign": zodiac,
        "birth_time_bucket": bucket,
        "today_day": today_info["today_day"],
        "today_planet": today_info["today_planet"],
        "prediction": f"{sign_messages.get(zodiac, 'General sign influence.')} {today_info['today_message']}"
    }


def generate_full_report(
    name: str,
    dob: str,
    mobile: str,
    time_of_birth: Optional[str] = None,
    today_str: Optional[str] = None,
    source_mode: str = "south_indian"
) -> Dict:
    name = clean_name(name) if name else None
    dob = normalize_dob(dob) if dob else None
    mobile = clean_mobile(mobile) if mobile else None

    if today_str:
        today_obj = datetime.strptime(today_str, "%Y-%m-%d").date()
    else:
        today_obj = date.today()

    person = PersonInput(
        raw_text=f"{name or ''} {dob or ''} {mobile or ''}".strip(),
        name=name,
        dob=dob,
        mobile=mobile
    )

    engine = AstrologyRuleEngine(source_mode=source_mode)
    base_result = engine.classify(person)

    birth_no = get_birth_number(dob) if dob else None
    destiny_no = get_destiny_number(dob) if dob else None
    name_no = get_name_number(name) if name else None
    mobile_no = get_mobile_number(mobile) if mobile else None
    primary_no = base_result["numbers"]["primary_number"]

    classification = base_result["classification"]
    compatible = classification.get("compatible_numbers", [])

    suggestions = {
        "name_change": name_change_suggestion(birth_no, destiny_no, name_no),
        "phone_change": phone_change_suggestion(primary_no, mobile_no, compatible),
    }

    numerology = {
        **base_result["numbers"],
        "planet": classification.get("planet"),
        "alternate_planet_reference": classification.get("alternate_planet_reference"),
        "lucky_day": classification.get("lucky_day"),
        "rahu_kalam_on_lucky_day": classification.get("rahu_kalam_on_lucky_day"),
        "compatible_numbers": compatible,
        "traits": classification.get("traits", []),
        "strengths": classification.get("strengths", []),
        "weaknesses": classification.get("weaknesses", []),
        "career_indications": classification.get("career_indications", []),
        "remedies": classification.get("remedies", []),
        "personalized_suggestions": classification.get("personalized_suggestions", []),
        "number_group": classification.get("number_group"),
        "graha_guna": classification.get("graha_guna"),
        "graha_energy_type": classification.get("graha_energy_type"),
        "planet_nature": classification.get("planet_nature"),
        "karmic_note": classification.get("karmic_note"),
        "shadow_planet_note": classification.get("shadow_planet_note"),
        "summary": numerology_summary_text(
            primary_no,
            classification.get("planet"),
            classification.get("traits", []),
        ),
    }

    astrology = simple_astrology_summary(dob, time_of_birth, today_obj)
    weekly_prediction = build_four_week_prediction(primary_no, today_obj)

    return {
        "input": {
            "name": name,
            "dob": dob,
            "mobile": mobile,
            "time_of_birth": time_of_birth,
            "today": today_obj.isoformat(),
            "source_mode": source_mode,
        },
        "numerology": numerology,
        "suggestions": suggestions,
        "weekly_prediction": weekly_prediction,
        "astrology": astrology,
    }


def format_full_report(data: Dict) -> str:
    lines = []
    lines.append("=== HYBRID NUMEROLOGY + SIMPLE ASTROLOGY REPORT ===")
    lines.append("")
    lines.append(f"Name           : {data['input']['name']}")
    lines.append(f"DOB            : {data['input']['dob']}")
    lines.append(f"Mobile         : {data['input']['mobile']}")
    lines.append(f"Time of Birth  : {data['input']['time_of_birth']}")
    lines.append(f"Today          : {data['input']['today']}")
    lines.append(f"Source Mode    : {data['input']['source_mode']}")
    lines.append("")

    n = data["numerology"]
    lines.append("---- NUMEROLOGY ----")
    lines.append(f"Birth Number   : {n['birth_number']}")
    lines.append(f"Destiny Number : {n['destiny_number']}")
    lines.append(f"Name Number    : {n['name_number']}")
    lines.append(f"Mobile Number  : {n['mobile_number']}")
    lines.append(f"Primary Number : {n['primary_number']}")
    lines.append(f"Planet         : {n['planet']}")
    lines.append(f"Alt Planet Ref : {n['alternate_planet_reference']}")
    lines.append(f"Lucky Day      : {n['lucky_day']}")
    lines.append(f"Rahu Kalam     : {n['rahu_kalam_on_lucky_day']}")
    lines.append(f"Group          : {n['number_group']}")
    lines.append(f"Guna           : {n['graha_guna']}")
    lines.append(f"Planet Nature  : {n['planet_nature']}")
    lines.append("Traits         : " + ", ".join(n["traits"]))
    lines.append("Strengths      : " + ", ".join(n["strengths"]))
    lines.append("Weaknesses     : " + ", ".join(n["weaknesses"]))
    lines.append("Summary        : " + n["summary"])
    if n["karmic_note"]:
        lines.append("Karmic Note    : " + n["karmic_note"])
    if n["shadow_planet_note"]:
        lines.append("Shadow Note    : " + n["shadow_planet_note"])
    lines.append("")

    lines.append("---- CHANGE SUGGESTIONS ----")
    lines.append("Name Suggestion : " + data["suggestions"]["name_change"])
    lines.append("Phone Suggestion: " + data["suggestions"]["phone_change"])
    lines.append("")

    a = data["astrology"]
    lines.append("---- SIMPLE ASTROLOGY ----")
    lines.append(f"Zodiac Sign      : {a['zodiac_sign']}")
    lines.append(f"Birth Time Bucket: {a['birth_time_bucket']}")
    lines.append(f"Today's Day      : {a['today_day']}")
    lines.append(f"Today's Planet   : {a['today_planet']}")
    lines.append("Astrology Note   : " + a["prediction"])
    lines.append("")

    lines.append("---- 4 WEEK PREDICTION ----")
    for week in data["weekly_prediction"]:
        lines.append(
            f"Week {week['week']} | Number {week['number']} | {week['theme']} -> {week['prediction']}"
        )

    return "\n".join(lines)