# Emotionally Aware Conversational LLM for Elderly Care

This repository contains a minimal MVP for an elderly care assistant with FastAPI backend, Streamlit frontend, and training scripts for domain adaptation using LoRA.

## Components

- **API**: FastAPI server in `api/` exposing chat, patient management, and card endpoints. Uses SQLite via SQLModel. The chat endpoint can return a patient's recorded medications when a nurse has stored them.
- **UI**: Streamlit app in `ui/` providing simple chat and patient pages.
- **Training**: `training/train.py` fine-tunes TinyLLaMA with LoRA adapters using domain data from WHO guidelines, dementia care scripts, and CAREGiver conversations.
- **Evaluation**: `eval/eval.py` scores model responses for safety and emotions using GoEmotions.
- **Scripts**: Utilities like `scripts/seed.py` to bootstrap demo data and `scripts/online_adapt.py` to run online learning from high-rated feedback.
- **Docker**: `docker-compose.yml` launches API and UI services.
- **Makefile**: helper targets for training, serving, evaluation, and adaptation.

## Key Features

- Medication queries surface stored prescriptions with a safety disclaimer.
- Safety filter blocks medical or toxic language and logs flags.
- Online learning script incrementally fine-tunes from highly rated chats.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt  # requirements file can be generated from pip freeze
python scripts/seed.py
uvicorn api.main:app --reload
streamlit run ui/app.py
```

## Tests

Run unit tests and API smoke tests:

```bash
pytest -q
```

## Dataset Preparation

Training expects JSONL records of the form:

```json
{"instruction": "...", "input": "user text", "emotion": "calm", "response": "...", "lang": "en"}
```

Source files should be derived from public domain health guidance:
WHO elderly care guidelines, dementia caregiver scripts, and the CAREGiver Conversations dataset. Each record should include one of the emotion tags `{calm, supportive, encouraging, empathetic}` and a language code. Do not include personal data.

## Docker

```bash
docker compose up --build
```
This starts the FastAPI server on port 8000 and the Streamlit UI on port 8501.

## Notes

This MVP uses a stub model for chat responses and simplified safety checks. Extend with real TinyLLaMA weights, translation, emotion detection, and robust guardrails for production use.
