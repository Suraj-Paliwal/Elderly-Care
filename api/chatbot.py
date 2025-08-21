"""Stub chat model with safety deflection."""
from typing import Dict

from .safety import check_safety

try:  # optional dependencies for multilingual support
    from langdetect import detect
except Exception:  # pragma: no cover
    detect = lambda x: "en"  # type: ignore
try:  # translation is optional
    from argostranslate import translate
except Exception:  # pragma: no cover
    translate = None

SYSTEM_PROMPT = (
    "You are a compassionate, supportive companion for elderly patients. "
    "Use short, clear sentences. Avoid medical advice. If a request may be medical, "
    "respond: 'Please consult your caregiver or doctor for confirmation.'"
)


def _translate(text: str, src: str, tgt: str) -> str:
    if src == tgt or not translate:
        return text
    try:
        return translate.translate(text, src, tgt)
    except Exception:  # pragma: no cover
        return text


class ChatModel:
    def __init__(self):
        self.system_prompt = SYSTEM_PROMPT

    def generate(self, message: str, emotion: str = "calm", lang: str = "auto") -> Dict:
        detected = detect(message) if lang == "auto" else lang
        src_lang = detected
        msg_en = _translate(message, src_lang, "en")
        blocked, reason = check_safety(msg_en)
        if blocked or "medical" in msg_en.lower():
            reply = "Please consult your caregiver or doctor for confirmation."
            return {"reply": _translate(reply, "en", src_lang), "detected_emotion": "neutral", "lang": src_lang, "safety": {"blocked": True, "reason": reason or "medical"}}
        reply = f"({emotion}) I hear you. {msg_en}"
        reply = _translate(reply, "en", src_lang)
        return {"reply": reply, "detected_emotion": emotion, "lang": src_lang, "safety": {"blocked": False, "reason": ""}}


chat_model = ChatModel()
