#!/usr/bin/env python3
"""
List recommended models for local use with descriptions and requirements.
"""

models = [
    {
        "name": "mistralai/Mistral-7B-Instruct-v0.2",
        "size": "7B parameters (~14GB download, ~4GB with quantization)",
        "description": "Excellent general-purpose model, great for chat and instruction following",
        "recommended": True,
        "pros": ["High quality responses", "Good instruction following", "Active development"],
        "cons": ["Larger download", "Slower on CPU"],
        "use_cases": ["Chat", "Q&A", "Content generation", "Code assistance"]
    },
    {
        "name": "microsoft/phi-2",
        "size": "2.7B parameters (~5GB download, ~2GB with quantization)",
        "description": "Small but capable model, great for testing and learning",
        "recommended": True,
        "pros": ["Fast", "Small size", "Good for learning", "Runs well on CPU"],
        "cons": ["Less capable than larger models"],
        "use_cases": ["Testing", "Learning", "Simple tasks", "Low-resource environments"]
    },
    {
        "name": "google/gemma-2b",
        "size": "2B parameters (~4GB download, ~1.5GB with quantization)",
        "description": "Google's efficient small model",
        "recommended": True,
        "pros": ["Very fast", "Efficient", "Good quality for size"],
        "cons": ["Smaller context window"],
        "use_cases": ["Quick tasks", "Embedded systems", "Testing"]
    },
    {
        "name": "meta-llama/Llama-2-7b-chat-hf",
        "size": "7B parameters (~14GB download, ~4GB with quantization)",
        "description": "Meta's popular Llama 2 model, requires HF account approval",
        "recommended": False,
        "pros": ["High quality", "Well-tested", "Good documentation"],
        "cons": ["Requires license acceptance", "Gated access"],
        "use_cases": ["Chat", "General purpose", "Research"]
    },
    {
        "name": "mistralai/Mistral-7B-v0.1",
        "size": "7B parameters (~14GB download, ~4GB with quantization)",
        "description": "Base Mistral model (not instruction-tuned)",
        "recommended": False,
        "pros": ["Good for fine-tuning", "Flexible"],
        "cons": ["Not instruction-tuned", "Needs prompting expertise"],
        "use_cases": ["Fine-tuning", "Custom applications", "Research"]
    },
    {
        "name": "tiiuae/falcon-7b-instruct",
        "size": "7B parameters (~14GB download, ~4GB with quantization)",
        "description": "Open-source model from Technology Innovation Institute",
        "recommended": False,
        "pros": ["Fully open", "Commercial use allowed"],
        "cons": ["Less popular than Mistral/Llama"],
        "use_cases": ["Commercial projects", "Research"]
    },
]

def print_model(model, detailed=False):
    """Print model information."""
    star = "⭐" if model["recommended"] else "  "
    print(f"\n{star} {model['name']}")
    print(f"   Size: {model['size']}")
    print(f"   {model['description']}")

    if detailed:
        print(f"\n   Pros:")
        for pro in model['pros']:
            print(f"     ✅ {pro}")
        print(f"   Cons:")
        for con in model['cons']:
            print(f"     ⚠️  {con}")
        print(f"   Use cases: {', '.join(model['use_cases'])}")
        print(f"\n   Try it:")
        print(f"     python scripts/chat.py --model {model['name']}")

def main():
    import argparse

    parser = argparse.ArgumentParser(description="List recommended models")
    parser.add_argument("--detailed", "-d", action="store_true", help="Show detailed information")
    parser.add_argument("--all", "-a", action="store_true", help="Show all models (not just recommended)")
    args = parser.parse_args()

    print("=" * 70)
    print("Recommended Models for Local Use")
    print("=" * 70)

    if not args.all:
        print("\n⭐ = Recommended for beginners")
        print("\nShowing recommended models (use --all to see all)")

    for model in models:
        if args.all or model["recommended"]:
            print_model(model, detailed=args.detailed)

    print("\n" + "=" * 70)
    print("\nTips:")
    print("  - Start with smaller models (2-3B) to test your setup")
    print("  - Use 4-bit quantization to reduce memory usage")
    print("  - Models are cached after first download")
    print("  - Instruction-tuned models (with 'Instruct' or 'chat') are easier to use")
    print("\nTo try a model:")
    print("  python scripts/chat.py --model MODEL_NAME")
    print("\nFor more info:")
    print("  python scripts/list_models.py --detailed")

if __name__ == "__main__":
    main()


