"""Utilities for building domain adaptation datasets.

The loader expects three sources:
    - WHO elderly care guidelines
    - Dementia care scripts
    - CAREGiver Conversations (emotional dialogues)
Each source is supplied as a plain text or JSONL file where each line
contains a single record. The function converts these sources into
instruction-style examples with emotion tags and language codes suitable
for fine-tuning.
"""
from __future__ import annotations

from pathlib import Path
from typing import Dict, Iterable, List
import json

EMOTION_TAGS = {"calm", "supportive", "encouraging", "empathetic"}

RUSSELL_TO_SIMPLE = {
    # minimal mapping of Russell's circumplex quadrants to simple tags
    "pleasant_low_arousal": "calm",
    "pleasant_high_arousal": "encouraging",
    "unpleasant_low_arousal": "supportive",
    "unpleasant_high_arousal": "empathetic",
}

def _load_lines(path: Path) -> Iterable[str]:
    """Yield stripped non-empty lines from *path* if the file exists."""
    if not path or not path.exists():
        return []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                yield line

def load_domain_datasets(who: str | None, dementia: str | None, caregiver: str | None) -> List[Dict]:
    """Return a list of training records from the three domain sources.

    Each record has keys: instruction, input, emotion, response, lang.
    The function is intentionally simple and does not bundle any
    copyrighted data. It only converts local text/JSONL files provided by
    the user into the expected schema.
    """
    records: List[Dict] = []

    for line in _load_lines(Path(who) if who else None):
        records.append({
            "instruction": "Summarize guideline",
            "input": line,
            "emotion": "calm",
            "response": "",
            "lang": "en",
        })

    for line in _load_lines(Path(dementia) if dementia else None):
        records.append({
            "instruction": "Respond to dementia scenario",
            "input": line,
            "emotion": "supportive",
            "response": "",
            "lang": "en",
        })

    # CAREGiver conversations are expected as JSONL with fields
    # {"prompt":..., "reply":..., "emotion":..., "lang":...}
    if caregiver and Path(caregiver).exists():
        with open(caregiver, "r", encoding="utf-8") as f:
            for raw in f:
                item = json.loads(raw)
                emotion = item.get("emotion", "empathetic")
                if emotion not in EMOTION_TAGS:
                    emotion = RUSSELL_TO_SIMPLE.get(emotion, "empathetic")
                records.append({
                    "instruction": "Caregiver dialog",
                    "input": item.get("prompt", ""),
                    "emotion": emotion,
                    "response": item.get("reply", ""),
                    "lang": item.get("lang", "en"),
                })

    return records
