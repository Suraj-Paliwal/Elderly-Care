from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select
from typing import List
from datetime import datetime
import json

from .database import init_db, get_session
from .auth import create_access_token, verify_password, get_password_hash, get_current_nurse
from .models import Nurse, Patient, Card, CardHistory, Feedback, Conversation, Message
from .chatbot import chat_model

app = FastAPI(title="Elderly Care Chatbot")


@app.on_event("startup")
def on_startup():
    init_db()


@app.post("/auth/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_session)):
    nurse = session.exec(select(Nurse).where(Nurse.email == form_data.username)).first()
    if not nurse or not verify_password(form_data.password, nurse.password_hash):
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    token = create_access_token({"sub": nurse.id})
    return {"access_token": token, "token_type": "bearer"}


@app.get("/me")
def me(nurse: Nurse = Depends(get_current_nurse)):
    return nurse


@app.post("/chat")
def chat(payload: dict, nurse: Nurse = Depends(get_current_nurse), session: Session = Depends(get_session)):
    user_message = payload.get("user_message", "")
    emotion = payload.get("emotion", "calm")
    lang = payload.get("lang", "auto")
    patient_id = payload.get("patient_id")
    conv = Conversation(patient_id=patient_id, created_by=nurse.id)
    session.add(conv)
    session.commit()
    session.refresh(conv)
    user_msg = Message(conversation_id=conv.id, role="user", text=user_message, emotion_tag=emotion, lang=lang)
    session.add(user_msg)
    session.commit()
    keywords = ["medication", "medicine", "pill", "drug"]
    if patient_id and any(k in user_message.lower() for k in keywords):
        patient = session.get(Patient, patient_id)
        if patient and patient.medications:
            reply = (
                f"Your recorded medications are: {patient.medications}. "
                "Please consult your caregiver or doctor for confirmation."
            )
            bot_msg = Message(
                conversation_id=conv.id,
                role="assistant",
                text=reply,
                emotion_tag=emotion,
                lang=lang,
            )
            session.add(bot_msg)
            session.commit()
            session.refresh(bot_msg)
            return {
                "reply": reply,
                "detected_emotion": emotion,
                "lang": lang,
                "safety": {"blocked": False, "reason": ""},
                "conversation_id": conv.id,
                "message_id": bot_msg.id,
            }
        else:
            reply = "Please consult your caregiver or doctor for confirmation."
            bot_msg = Message(
                conversation_id=conv.id,
                role="assistant",
                text=reply,
                emotion_tag=emotion,
                lang=lang,
                safety_flags_json='{"reason":"unknown_medication"}'
            )
            session.add(bot_msg)
            session.commit()
            session.refresh(bot_msg)
            return {
                "reply": reply,
                "detected_emotion": emotion,
                "lang": lang,
                "safety": {"blocked": True, "reason": "unknown_medication"},
                "conversation_id": conv.id,
                "message_id": bot_msg.id,
            }
    result = chat_model.generate(user_message, emotion=emotion, lang=lang)
    bot_msg = Message(
        conversation_id=conv.id,
        role="assistant",
        text=result["reply"],
        emotion_tag=result["detected_emotion"],
        lang=result["lang"],
        safety_flags_json=json.dumps(result["safety"]),
    )
    session.add(bot_msg)
    session.commit()
    session.refresh(bot_msg)
    result.update({"conversation_id": conv.id, "message_id": bot_msg.id})
    return result


@app.post("/feedback")
def feedback(payload: dict, nurse: Nurse = Depends(get_current_nurse), session: Session = Depends(get_session)):
    message_id = payload.get("message_id")
    rating = payload.get("rating")
    fb = Feedback(message_id=message_id, rating=rating, notes=payload.get("notes"), nurse_id=nurse.id)
    session.add(fb)
    session.commit()
    session.refresh(fb)
    return fb


@app.post("/patients")
def create_patient(patient: Patient, session: Session = Depends(get_session), nurse: Nurse = Depends(get_current_nurse)):
    session.add(patient)
    session.commit()
    session.refresh(patient)
    return patient


@app.get("/patients", response_model=List[Patient])
def list_patients(session: Session = Depends(get_session), nurse: Nurse = Depends(get_current_nurse)):
    return session.exec(select(Patient)).all()


@app.get("/patients/{patient_id}")
def get_patient(patient_id: int, session: Session = Depends(get_session), nurse: Nurse = Depends(get_current_nurse)):
    patient = session.get(Patient, patient_id)
    if not patient:
        raise HTTPException(404, "patient not found")
    return patient


@app.post("/patients/{patient_id}/cards")
def create_card(patient_id: int, card: Card, session: Session = Depends(get_session), nurse: Nurse = Depends(get_current_nurse)):
    card.patient_id = patient_id
    card.created_by = nurse.id
    session.add(card)
    session.commit()
    session.refresh(card)
    history = CardHistory(card_id=card.id, nurse_id=nurse.id, event="create", after_json=card.json())
    session.add(history)
    session.commit()
    return card


@app.patch("/cards/{card_id}")
def update_card(card_id: int, payload: dict, session: Session = Depends(get_session), nurse: Nurse = Depends(get_current_nurse)):
    card = session.get(Card, card_id)
    if not card:
        raise HTTPException(404, "card not found")
    before = card.json()
    for field in ["status", "note", "title"]:
        if field in payload:
            setattr(card, field, payload[field])
    card.updated_at = datetime.utcnow()
    session.add(card)
    session.commit()
    history = CardHistory(card_id=card.id, nurse_id=nurse.id, event="update", before_json=before, after_json=card.json())
    session.add(history)
    session.commit()
    return card


@app.get("/cards/{card_id}/history", response_model=List[CardHistory])
def card_history(card_id: int, session: Session = Depends(get_session), nurse: Nurse = Depends(get_current_nurse)):
    return session.exec(select(CardHistory).where(CardHistory.card_id == card_id).order_by(CardHistory.ts)).all()
