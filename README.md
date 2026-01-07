# Local LLM Experimentation

This project is set up for running, fine-tuning, and experimenting with Large Language Models (LLMs) locally.

## What is Hugging Face?

Hugging Face is a platform and ecosystem for machine learning, particularly focused on:

- **Model Hub**: A repository of thousands of pre-trained models you can download and use
- **Transformers Library**: Python library for easily loading and using these models
- **Datasets**: Pre-made datasets for training/fine-tuning
- **Tools**: Various utilities for training, inference, and deployment

Think of it like GitHub, but for AI models instead of code.

## Project Structure

```
local-llms/
├── models/              # Downloaded models stored here
├── data/                # Your training/fine-tuning data
├── scripts/             # Utility scripts
├── notebooks/           # Jupyter notebooks for experimentation
├── outputs/             # Fine-tuned models and results
└── requirements.txt     # Python dependencies
```

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run Your First Model

```bash
python scripts/run_mistral.py
```

### 3. Fine-tune a Model

```bash
python scripts/finetune_example.py
```

## Hardware Acceleration

This setup will automatically detect and use:

- **NPU** (Neural Processing Unit) - if supported by the model
- **GPU** (if available)
- **CPU** (fallback)

## Models to Try

### Mistral Models

- `mistralai/Mistral-7B-v0.1` - Base model (7B parameters)
- `mistralai/Mistral-7B-Instruct-v0.2` - Instruction-tuned version

### Other Great Models

- `meta-llama/Llama-2-7b-chat-hf` - Meta's Llama 2
- `google/gemma-2b` - Google's smaller model
- `microsoft/phi-2` - Microsoft's efficient 2.7B model

## Common Tasks

### Chat with a Model

```bash
python scripts/chat.py --model mistralai/Mistral-7B-Instruct-v0.2
```

### Fine-tune on Your Data

```bash
python scripts/finetune.py --model mistralai/Mistral-7B-v0.1 --data data/my_dataset.json
```

### Generate Text

```bash
python scripts/generate.py --model mistralai/Mistral-7B-v0.1 --prompt "Your prompt here"
```

## Cost Savings

Running locally means:

- ✅ No API costs
- ✅ Complete privacy
- ✅ Unlimited usage
- ✅ Full control over the model

## Tips

1. **Start Small**: Begin with smaller models (2-7B parameters) to ensure they run well
2. **Quantization**: Use 4-bit or 8-bit quantization to reduce memory usage
3. **Caching**: Models are cached after first download (~4-14GB per model)
4. **NPU Support**: Currently limited; most models run on CPU/GPU

## Resources

- [Hugging Face Documentation](https://huggingface.co/docs)
- [Transformers Guide](https://huggingface.co/docs/transformers/index)
- [Fine-tuning Tutorial](https://huggingface.co/docs/transformers/training)
