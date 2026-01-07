#!/usr/bin/env python3
"""
Generate text from a prompt using a local LLM.
Usage: python generate.py --prompt "Your prompt here" [--model MODEL_NAME]
"""

import argparse
import importlib
import sys
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig


def get_quantization_config() -> BitsAndBytesConfig | None:
    """Return a 4-bit quantization config if bitsandbytes + CUDA are available; else None."""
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


def main():
    parser = argparse.ArgumentParser(description="Generate text with a local LLM")
    parser.add_argument(
        "--prompt",
        required=True,
        help="Text prompt to generate from",
    )
    parser.add_argument(
        "--model",
        default="microsoft/phi-2",
        help="Model name from Hugging Face",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=256,
        help="Maximum tokens to generate",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.7,
        help="Sampling temperature (0.0 to 1.0)",
    )
    args = parser.parse_args()

    print(f"🚀 Loading {args.model}...")

    quantization_config = get_quantization_config()
    if quantization_config is None and ("7b" in args.model.lower() or "mistral" in args.model.lower()):
        print("ℹ️  No GPU/bitsandbytes detected. Running 7B models on CPU is likely to OOM or be very slow.")
        print("    Tip: Try a smaller model, e.g., '--model microsoft/phi-2' or '--model google/gemma-2b'.\n")

    try:
        # Load model and tokenizer
        tokenizer = AutoTokenizer.from_pretrained(args.model, trust_remote_code=True)
        if tokenizer.pad_token_id is None and tokenizer.eos_token_id is not None:
            tokenizer.pad_token = tokenizer.eos_token

        model = AutoModelForCausalLM.from_pretrained(
            args.model,
            device_map="auto",
            quantization_config=quantization_config,
            trust_remote_code=True,
        )

        print("✅ Model loaded!\n")

        # Format prompt for instruction models
        if "instruct" in args.model.lower() or "chat" in args.model.lower():
            formatted_prompt = f"[INST] {args.prompt} [/INST]"
        else:
            formatted_prompt = args.prompt

        print("Generating...\n")

        # Tokenize and generate
        inputs = tokenizer(formatted_prompt, return_tensors="pt").to(model.device)

        outputs = model.generate(
            **inputs,
            max_new_tokens=args.max_tokens,
            temperature=args.temperature,
            top_p=0.9,
            do_sample=True if args.temperature > 0 else False,
            pad_token_id=tokenizer.eos_token_id,
        )

        # Decode response
        response = tokenizer.decode(outputs[0], skip_special_tokens=True)

        # Extract just the response for instruction models
        if "[/INST]" in response:
            response = response.split("[/INST]")[-1].strip()

        print("=" * 60)
        print("GENERATED TEXT:")
        print("=" * 60)
        print(response)
        print("=" * 60)

    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()


