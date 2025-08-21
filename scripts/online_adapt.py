"""Online learning script that fine-tunes the model on recent feedback."""
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
import subprocess

from sqlmodel import Session, select, create_engine

from api.models import Message, Feedback


def collect_examples(db_url: str, min_rating: int = 4):
    """Return list of conversation snippets with rating >= *min_rating*."""
    engine = create_engine(db_url)
    examples = []
    with Session(engine) as session:
        stmt = (
            select(Message, Feedback)
            .where(Message.id == Feedback.message_id)
            .where(Feedback.rating >= min_rating)
        )
        for msg, fb in session.exec(stmt):
            examples.append(
                {
                    "instruction": "continued dialog",
                    "input": msg.text,
                    "emotion": msg.emotion_tag or "calm",
                    "response": msg.text,  # placeholder echo
                    "lang": msg.lang,
                }
            )
    return examples


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", type=str, default="sqlite:///app.db")
    parser.add_argument("--out", type=str, default="./adapters")
    parser.add_argument("--min-rating", type=int, default=4)
    args = parser.parse_args()

    examples = collect_examples(args.db, args.min_rating)
    if not examples:
        print("No feedback examples available")
        return

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    data_path = out_dir / "online_buffer.jsonl"
    with data_path.open("w", encoding="utf-8") as f:
        for ex in examples:
            f.write(json.dumps(ex) + "\n")

    timestamp = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
    adapter_dir = out_dir / f"lora-{timestamp}"
    subprocess.run(
        [
            "python",
            "training/train.py",
            "--caregiver",
            str(data_path),
            "--output",
            str(adapter_dir),
        ],
        check=False,
    )


if __name__ == "__main__":
    main()
