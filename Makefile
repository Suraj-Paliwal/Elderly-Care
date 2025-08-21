train:
python training/train.py --who data/who.txt --dementia data/dementia.txt --caregiver data/caregiver.jsonl --output lora

serve:
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

ui:
streamlit run ui/app.py

eval:
python eval/eval.py --data data/outputs.jsonl

adapt:
python scripts/online_adapt.py --db sqlite:///app.db --out adapters
