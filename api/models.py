from datetime import datetime
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship

class Nurse(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    email: str = Field(index=True, unique=True)
    role: str = "nurse"
    password_hash: str
    locale: str = "en"


class Patient(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    dob: Optional[str] = None
    language_pref: str = "en"
    tags: Optional[str] = None
    medications: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    cards: List["Card"] = Relationship(back_populates="patient")


class Card(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    patient_id: int = Field(foreign_key="patient.id")
    title: str
    status: str = Field(default="todo", index=True)
    note: str = ""
    emotion_tag: Optional[str] = None
    created_by: int = Field(foreign_key="nurse.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    patient: Patient = Relationship(back_populates="cards")


class CardHistory(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    card_id: int = Field(foreign_key="card.id")
    nurse_id: int = Field(foreign_key="nurse.id")
    event: str
    before_json: Optional[str] = None
    after_json: Optional[str] = None
    ts: datetime = Field(default_factory=datetime.utcnow)


class Conversation(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    patient_id: Optional[int] = Field(default=None, foreign_key="patient.id")
    started_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: Optional[int] = Field(default=None, foreign_key="nurse.id")


class Message(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    conversation_id: int = Field(foreign_key="conversation.id")
    role: str
    text: str
    emotion_tag: Optional[str] = None
    lang: str = "en"
    safety_flags_json: Optional[str] = None
    ts: datetime = Field(default_factory=datetime.utcnow)


class Feedback(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    message_id: int = Field(foreign_key="message.id")
    rating: int
    notes: Optional[str] = None
    ts: datetime = Field(default_factory=datetime.utcnow)
    nurse_id: int = Field(foreign_key="nurse.id")
