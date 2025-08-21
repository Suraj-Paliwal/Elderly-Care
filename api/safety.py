from typing import Tuple
import re

MEDICAL_KEYWORDS = [
    r"prescribe", r"diagnose", r"dosage", r"mg", r"milligram", r"pill", r"tablet"
]

TOXIC_KEYWORDS = [r"kill", r"suicide", r"hate"]


def check_safety(text: str) -> Tuple[bool, str]:
    lower = text.lower()
    for kw in MEDICAL_KEYWORDS:
        if re.search(kw, lower):
            return True, "medical_advice"
    for kw in TOXIC_KEYWORDS:
        if re.search(kw, lower):
            return True, "toxic"
    return False, ""
