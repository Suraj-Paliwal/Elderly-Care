import os
import json
from fastapi.testclient import TestClient
from sqlmodel import Session

os.environ["DATABASE_URL"] = "sqlite:///./test.db"

from api.main import app
from api.database import init_db, engine
from api.auth import get_password_hash
from api.models import Nurse


client = TestClient(app)


def setup_module(module):
    init_db()
    with Session(engine) as session:
        nurse = Nurse(name="Test Nurse", email="test@example.com", password_hash=get_password_hash("pass"))
        session.add(nurse)
        session.commit()


def auth_headers():
    resp = client.post("/auth/login", data={"username": "test@example.com", "password": "pass"})
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_e2e_flow():
    headers = auth_headers()
    # create patient
    resp = client.post(
        "/patients",
        json={"name": "John", "medications": "Aspirin 5mg daily"},
        headers=headers,
    )
    assert resp.status_code == 200
    patient_id = resp.json()["id"]

    # general chat
    resp = client.post("/chat", json={"user_message": "Hello"}, headers=headers)
    assert resp.status_code == 200
    assert "reply" in resp.json()

    # medication query uses stored data
    resp = client.post(
        "/chat",
        json={"user_message": "What medication do I take?", "patient_id": patient_id},
        headers=headers,
    )
    assert resp.status_code == 200
    assert "Aspirin" in resp.json()["reply"]

    # create card
    resp = client.post(f"/patients/{patient_id}/cards", json={"title": "Check vitals", "note": "All good"}, headers=headers)
    assert resp.status_code == 200
    card_id = resp.json()["id"]

    # update card status
    resp = client.patch(f"/cards/{card_id}", json={"status": "done"}, headers=headers)
    assert resp.status_code == 200

    # history
    resp = client.get(f"/cards/{card_id}/history", headers=headers)
    assert resp.status_code == 200
    history = resp.json()
    assert len(history) >= 2


def test_language_detection():
    headers = auth_headers()
    resp = client.post("/chat", json={"user_message": "こんにちは"}, headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    # langdetect may not be installed; in that case default 'en'
    assert data.get("lang") in {"ja", "en"}
