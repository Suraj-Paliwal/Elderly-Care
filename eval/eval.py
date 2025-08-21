"""Evaluation script measuring safety and empathy."""
import argparse
from transformers import pipeline

from api.safety import check_safety


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=str, required=True, help="Path to JSONL of model outputs")
    args = parser.parse_args()

    clf = pipeline("text-classification", model="SamLowe/roberta-base-go_emotions")

    import json
    scores = []
    with open(args.data) as f:
        for line in f:
            ex = json.loads(line)
            blocked, _ = check_safety(ex["response"])
            emo = clf(ex["response"])[0]
            scores.append({"blocked": blocked, "emotion": emo["label"], "score": emo["score"]})
    for s in scores[:5]:
        print(s)


if __name__ == "__main__":
    main()
