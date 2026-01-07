#!/usr/bin/env python3
"""
Interactive chat interface for local LLMs.
Usage: python chat.py [--model MODEL_NAME]
"""

import argparse
import sys
import importlib
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig


def model_is_instruct(model_name: str) -> bool:
    """Heuristic: treat models with 'instruct' or 'chat' as instruction models."""
    name = model_name.lower()
    return ("instruct" in name) or ("chat" in name)


def build_prompt(conversation_history, user_message, instruction_style: bool) -> str:
    """Format the conversation depending on whether the model expects instruction format."""
    if instruction_style:
        prompt = ""
        for msg in conversation_history:
            if msg["role"] == "user":
                prompt += f"[INST] {msg['content']} [/INST]"
            else:
                prompt += f" {msg['content']}\n"
        prompt += f"[INST] {user_message} [/INST]"
        return prompt
    else:
        # Simple chat format for base models: prefix roles
        transcript = ""
        for msg in conversation_history:
            role = "User" if msg["role"] == "user" else "Assistant"
            transcript += f"{role}: {msg['content']}\n"
        transcript += f"User: {user_message}\nAssistant:"
        return transcript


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
    parser = argparse.ArgumentParser(description="Chat with a local LLM")
    parser.add_argument(
        "--model",
        default="microsoft/phi-2",
        help="Model name from Hugging Face",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=512,
        help="Maximum tokens to generate",
    )
    args = parser.parse_args()

    print(f"🚀 Loading {args.model}...")
    print("This may take a few minutes on first run.\n")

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

        print("✅ Model loaded! Starting chat...\n")
        print("=" * 60)
        print("Interactive Chat (type 'quit' or 'exit' to end)")
        print("=" * 60)
        print()

        conversation_history = []
        instruction_style = model_is_instruct(args.model)

        while True:
            # Get user input
            try:
                user_input = input("You: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\n\n👋 Goodbye!")
                break

            if user_input.lower() in ["quit", "exit", "q"]:
                print("\n👋 Goodbye!")
                break

            if not user_input:
                continue

            # Format prompt with conversation history
            prompt = build_prompt(conversation_history, user_input, instruction_style)

            # Tokenize and generate
            inputs = tokenizer(prompt, return_tensors="pt").to(model.device)

            print("Assistant: ", end="", flush=True)

            outputs = model.generate(
                **inputs,
                max_new_tokens=args.max_tokens,
                temperature=0.7,
                top_p=0.9,
                do_sample=True,
                pad_token_id=tokenizer.eos_token_id,
            )

            # Decode response
            full_response = tokenizer.decode(outputs[0], skip_special_tokens=True)

            # Extract just the new response for instruction models
            if instruction_style and "[/INST]" in full_response:
                response = full_response.split("[/INST]")[-1].strip()
            else:
                # For base models, take everything after the last "Assistant:" if present
                marker = "Assistant:"
                response = full_response.split(marker)[-1].strip() if marker in full_response else full_response

            print(response)
            print()

            # Update conversation history
            conversation_history.append({"role": "user", "content": user_input})
            conversation_history.append({"role": "assistant", "content": response})

            # Keep conversation history manageable (last 5 exchanges)
            if len(conversation_history) > 10:
                conversation_history = conversation_history[-10:]

    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()


