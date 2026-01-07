# Quick Start Guide

Get up and running with local LLMs in 5 minutes!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:

- PyTorch (deep learning framework)
- Transformers (Hugging Face library for models)
- Accelerate & bitsandbytes (for optimization)
- PEFT & TRL (for fine-tuning)

**Note**: Installation may take 5-10 minutes depending on your internet speed.

## Step 2: Check Your Hardware

```bash
python scripts/check_hardware.py
```

This will show:

- Available RAM and disk space
- GPU/CUDA availability
- NPU detection
- Recommended models for your system

## Step 3: Run Your First Model

### Option A: Quick Demo (Recommended)

```bash
python scripts/run_mistral.py
```

This will:

1. Download Mistral-7B-Instruct (~14GB, one-time)
2. Load it with 4-bit quantization (uses ~4GB RAM)
3. Generate a response to a test prompt

**First run takes 10-20 minutes** for download. Subsequent runs are instant!

### Option B: Interactive Chat

```bash
python scripts/chat.py
```

Chat with the model in your terminal. Type your questions and get responses!

### Option C: Generate from a Prompt

```bash
python scripts/generate.py --prompt "Explain quantum computing in simple terms"
```

## Step 4: Try Different Models

### Smaller/Faster Models (Good for Testing)

```bash
# Microsoft Phi-2 (2.7B parameters, ~5GB download)
python scripts/chat.py --model microsoft/phi-2

# Google Gemma 2B (2B parameters, ~4GB download)
python scripts/chat.py --model google/gemma-2b
```

### Larger/More Powerful Models

```bash
# Mistral 7B (7B parameters, ~14GB download)
python scripts/chat.py --model mistralai/Mistral-7B-Instruct-v0.2

# Llama 2 7B (7B parameters, ~14GB download)
# Note: Requires accepting license on Hugging Face
python scripts/chat.py --model meta-llama/Llama-2-7b-chat-hf
```

## Step 5: Experiment with Jupyter

```bash
jupyter notebook notebooks/01_getting_started.ipynb
```

Interactive notebook with examples and experiments.

## Common Issues & Solutions

### "Out of Memory" Error

- Try a smaller model (phi-2 or gemma-2b)
- Close other applications
- The 4-bit quantization should help, but very large models need 16GB+ RAM

### "CUDA out of memory"

- Models will automatically fall back to CPU if GPU memory is insufficient
- CPU inference is slower but works fine

### Slow Generation

- First generation is always slower (model loading)
- CPU inference is 5-10x slower than GPU
- Smaller models generate faster

### Download Issues

- Models are downloaded from Hugging Face
- Requires internet connection on first run
- Downloads are cached in `~/.cache/huggingface/`
- Can take 10-30 minutes depending on model size and internet speed

### NPU Not Being Used

- NPU support is still emerging in PyTorch
- Most models currently use CPU/GPU
- This is normal and expected

## What's Next?

1. **Try the Web Interface**: Modern chat UI with streaming responses
   - Backend: `python -m uvicorn server.main:app --reload --port 8000`
   - Frontend: `cd web && npm install && npm run dev`
   - Open: `http://localhost:5173`
   - See [WEB_INTERFACE.md](WEB_INTERFACE.md) for full guide
2. **Fine-tune a model**: `python scripts/finetune_example.py`
3. **Create your own dataset**: Edit `data/example_dataset.json`
4. **Build an application**: Use the models in your own Python code
5. **Explore more models**: Visit [Hugging Face Model Hub](https://huggingface.co/models)

## Key Concepts

### What is Hugging Face?

A platform for sharing AI models. Think "GitHub for AI models."

### What is Quantization?

Reduces model size by using fewer bits per number. 4-bit quantization makes a 14GB model fit in ~4GB RAM with minimal quality loss.

### What is LoRA/PEFT?

Efficient fine-tuning methods that only train a small portion of the model, saving time and memory.

### What is a Token?

A piece of text (word, subword, or character). Models process text as tokens. ~1 token ≈ 0.75 words in English.

## Cost Comparison

**Running Locally (One-time costs):**

- Electricity: ~$0.01-0.05 per hour
- Initial setup: Free
- Unlimited usage: ✅

**Using API Services (Ongoing costs):**

- GPT-4: ~$0.03 per 1K tokens
- Claude: ~$0.01 per 1K tokens
- Typical conversation: $0.10-0.50

**Break-even**: After ~100-1000 conversations, local is cheaper!

## Resources

- [Hugging Face Docs](https://huggingface.co/docs)
- [Transformers Guide](https://huggingface.co/docs/transformers)
- [Model Hub](https://huggingface.co/models)
- [PEFT Documentation](https://huggingface.co/docs/peft)

## Need Help?

Check the main [README.md](README.md) for more detailed information!

