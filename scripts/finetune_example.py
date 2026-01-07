#!/usr/bin/env python3
"""
Example script for fine-tuning a model on custom data.
This uses LoRA (Low-Rank Adaptation) for efficient fine-tuning.

Usage: python finetune_example.py
"""

import importlib
import torch
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    TrainingArguments,
    Trainer,
    BitsAndBytesConfig
)
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from datasets import Dataset
import json
import os

def create_example_dataset():
    """Create a simple example dataset for demonstration."""
    examples = [
        {
            "instruction": "What is machine learning?",
            "response": "Machine learning is a subset of artificial intelligence that enables systems to learn and improve from experience without being explicitly programmed."
        },
        {
            "instruction": "Explain neural networks simply.",
            "response": "Neural networks are computing systems inspired by biological brains. They consist of interconnected nodes (neurons) that process information in layers to recognize patterns and make decisions."
        },
        {
            "instruction": "What is deep learning?",
            "response": "Deep learning is a type of machine learning that uses neural networks with multiple layers. These deep networks can learn complex patterns from large amounts of data."
        },
        {
            "instruction": "What is natural language processing?",
            "response": "Natural language processing (NLP) is a field of AI that focuses on enabling computers to understand, interpret, and generate human language in a meaningful way."
        },
    ]

    return Dataset.from_list(examples)

def format_instruction(example):
    """Format examples into instruction-response pairs."""
    return {
        "text": f"[INST] {example['instruction']} [/INST] {example['response']}"
    }

def main():
    print("🚀 Fine-tuning Example with LoRA")
    print("=" * 60)
    print("\nThis is a demonstration of fine-tuning using a small dataset.")
    print("For real fine-tuning, you'd use a larger dataset.\n")

    # Configuration (default to a smaller model for accessibility)
    model_name = "microsoft/phi-2"
    output_dir = "../outputs/phi2-finetuned"

    print(f"Model: {model_name}")
    print(f"Output: {output_dir}\n")

    # Create example dataset
    print("Creating example dataset...")
    dataset = create_example_dataset()
    dataset = dataset.map(format_instruction)
    print(f"Dataset size: {len(dataset)} examples\n")

    # Configure quantization if GPU + bitsandbytes available; else None (CPU training)
    def get_quant_config():
        if not torch.cuda.is_available():
            return None
        try:
            importlib.import_module("bitsandbytes")
        except Exception:
            return None
        return BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_compute_dtype=torch.float16,
            bnb_4bit_use_double_quant=True,
            bnb_4bit_quant_type="nf4",
        )
    quantization_config = get_quant_config()

    print("Loading model and tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        quantization_config=quantization_config,
        device_map="auto",
        trust_remote_code=True
    )

    # Prepare model for training
    if quantization_config is not None:
        # QLoRA path (GPU required)
        model = prepare_model_for_kbit_training(model)
    else:
        print("ℹ️  Training without bitsandbytes (CPU or non-QLoRA). This may be slow.")

    # Configure LoRA
    print("Configuring LoRA...")
    lora_config = LoraConfig(
        r=16,  # Rank
        lora_alpha=32,
        # Use a safe default for many architectures; adjust per model if needed
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM"
    )

    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    # Tokenize dataset
    def tokenize_function(examples):
        return tokenizer(
            examples["text"],
            truncation=True,
            max_length=512,
            padding="max_length"
        )

    print("\nTokenizing dataset...")
    tokenized_dataset = dataset.map(tokenize_function, batched=True)

    # Training arguments
    training_args = TrainingArguments(
        output_dir=output_dir,
        num_train_epochs=3,
        per_device_train_batch_size=1,
        gradient_accumulation_steps=4,
        learning_rate=2e-4,
        logging_steps=1,
        save_steps=10,
        save_total_limit=2,
        fp16=torch.cuda.is_available(),
        optim="paged_adamw_8bit" if quantization_config is not None else "adamw_torch",
        warmup_steps=2,
    )

    # Create trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_dataset,
        tokenizer=tokenizer,
    )

    print("\n" + "=" * 60)
    print("Starting fine-tuning...")
    print("=" * 60 + "\n")

    # Train
    trainer.train()

    # Save the fine-tuned model
    print("\nSaving fine-tuned model...")
    model.save_pretrained(output_dir)
    tokenizer.save_pretrained(output_dir)

    print("\n" + "=" * 60)
    print("✅ Fine-tuning complete!")
    print("=" * 60)
    print(f"\nModel saved to: {output_dir}")
    print("\nTo use your fine-tuned model:")
    print(f"  python generate.py --model {output_dir} --prompt 'Your prompt'")
    print("\nNote: This was a minimal example. For production fine-tuning:")
    print("  - Use a larger dataset (hundreds to thousands of examples)")
    print("  - Train for more epochs")
    print("  - Use validation data to prevent overfitting")
    print("  - Experiment with hyperparameters")

if __name__ == "__main__":
    main()


