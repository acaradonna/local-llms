#!/usr/bin/env python3
"""
Simple script to run Mistral model locally.
This will download the model on first run (about 14GB).
"""

import importlib
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
import sys

def main():
    print("🚀 Loading Mistral-7B-Instruct model...")
    print("Note: First run will download ~14GB. Subsequent runs will use cached model.\n")

    model_name = "mistralai/Mistral-7B-Instruct-v0.2"

    # Require GPU + bitsandbytes for a smooth Mistral-7B experience
    if not torch.cuda.is_available():
        print("❌ No GPU detected. Running Mistral-7B on CPU is impractical (OOM/very slow).")
        print("   Try a smaller model instead, e.g.:")
        print("     python scripts/chat.py --model microsoft/phi-2")
        print("   Or use GGUF + llama.cpp for CPU-quantized inference.")
        sys.exit(1)
    try:
        importlib.import_module("bitsandbytes")
    except Exception:
        print("❌ bitsandbytes is not installed or unavailable.")
        print("   Install GPU requirements: pip install -r requirements.gpu.txt")
        sys.exit(1)

    # Configure 4-bit quantization to reduce memory usage
    quantization_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_use_double_quant=True,
        bnb_4bit_quant_type="nf4"
    )

    try:
        # Load tokenizer
        print("Loading tokenizer...")
        tokenizer = AutoTokenizer.from_pretrained(model_name)

        # Load model with quantization
        print("Loading model (this may take a few minutes)...")
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            quantization_config=quantization_config,
            device_map="auto",  # Automatically use best available device
            trust_remote_code=True
        )

        print("✅ Model loaded successfully!\n")

        # Example prompt
        prompt = """[INST] You are a helpful AI assistant. Please answer the following question:

What are the benefits of running LLMs locally? [/INST]"""

        print("Generating response...\n")

        # Tokenize input
        inputs = tokenizer(prompt, return_tensors="pt").to(model.device)

        # Generate response
        outputs = model.generate(
            **inputs,
            max_new_tokens=256,
            temperature=0.7,
            top_p=0.9,
            do_sample=True,
            pad_token_id=tokenizer.eos_token_id
        )

        # Decode and print response
        response = tokenizer.decode(outputs[0], skip_special_tokens=True)

        # Extract just the response part (after [/INST])
        if "[/INST]" in response:
            response = response.split("[/INST]")[-1].strip()

        print("=" * 60)
        print("RESPONSE:")
        print("=" * 60)
        print(response)
        print("=" * 60)

        print("\n✅ Success! You're now running Mistral locally!")
        print("\nNext steps:")
        print("  - Try chat.py for interactive conversations")
        print("  - Try finetune_example.py to customize the model")

    except Exception as e:
        print(f"❌ Error: {e}")
        print("\nTroubleshooting:")
        print("  1. Make sure you've installed requirements: pip install -r requirements.txt")
        print("  2. Check you have enough disk space (~14GB for model)")
        print("  3. Ensure you have internet connection for first download")
        sys.exit(1)

if __name__ == "__main__":
    main()


