"""LoRA fine-tuning script for TinyLLaMA with domain adapters."""
import argparse
from typing import List
from datasets import Dataset
from transformers import AutoModelForCausalLM, AutoTokenizer, Trainer, TrainingArguments
from peft import LoraConfig, get_peft_model

from .datasets import load_domain_datasets


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--who", type=str, help="WHO guidelines text file")
    parser.add_argument("--dementia", type=str, help="Dementia care scripts text file")
    parser.add_argument("--caregiver", type=str, help="CAREGiver conversations JSONL file")
    parser.add_argument("--output", type=str, default="./lora")
    args = parser.parse_args()

    model_name = "TinyLLaMA/TinyLLaMA-1.1B-Chat-v1.0"  # placeholder
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForCausalLM.from_pretrained(model_name, load_in_4bit=True, device_map="auto")

    records: List[dict] = load_domain_datasets(args.who, args.dementia, args.caregiver)
    dataset = Dataset.from_list(records)

    lora_config = LoraConfig(r=8, lora_alpha=16, target_modules=["q_proj", "v_proj"], lora_dropout=0.05, bias="none", task_type="CAUSAL_LM")
    model = get_peft_model(model, lora_config)

    def tokenize(example):
        prompt = f"Instruction: {example['instruction']}\nInput: {example['input']}\nEmotion: {example['emotion']}\nResponse:"
        target = example["response"] + tokenizer.eos_token
        full = prompt + target
        tokens = tokenizer(full, truncation=True, max_length=512)
        tokens["labels"] = tokens["input_ids"].copy()
        return tokens

    tokenized = dataset.map(tokenize)

    training_args = TrainingArguments(
        output_dir=args.output,
        per_device_train_batch_size=1,
        gradient_accumulation_steps=16,
        num_train_epochs=1,
        learning_rate=2e-4,
        fp16=True,
        logging_steps=10,
    )

    trainer = Trainer(model=model, args=training_args, train_dataset=tokenized)
    trainer.train()
    model.save_pretrained(args.output)
    tokenizer.save_pretrained(args.output)


if __name__ == "__main__":
    main()
