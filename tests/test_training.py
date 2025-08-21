import json
from pathlib import Path

from training.datasets import load_domain_datasets
from scripts.online_adapt import collect_examples
from sqlmodel import SQLModel, create_engine, Session
from api.models import Message, Feedback


def test_load_domain_datasets(tmp_path):
    who = tmp_path / "who.txt"
    who.write_text("Stay active\n")
    dementia = tmp_path / "dementia.txt"
    dementia.write_text("Patient repeats question\n")
    caregiver = tmp_path / "care.jsonl"
    caregiver.write_text(json.dumps({"prompt": "How are you?", "reply": "I am here", "emotion": "empathetic", "lang": "en"}) + "\n")

    records = load_domain_datasets(str(who), str(dementia), str(caregiver))
    assert len(records) == 3
    assert {"instruction", "input", "emotion", "response", "lang"}.issubset(records[0].keys())


def test_collect_examples(tmp_path):
    db_url = f"sqlite:///{tmp_path/'test.db'}"
    engine = create_engine(db_url)
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        msg = Message(conversation_id=1, role="user", text="hello", emotion_tag="calm", lang="en")
        session.add(msg)
        session.commit()
        session.refresh(msg)
        fb = Feedback(message_id=msg.id, rating=5, notes="good", nurse_id=1)
        session.add(fb)
        session.commit()
    examples = collect_examples(db_url, 4)
    assert len(examples) == 1
    assert examples[0]["input"] == "hello"
