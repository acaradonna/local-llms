# Web Interface Guide

This guide explains how to use the web interface for interacting with local LLMs.

## Overview

The web interface consists of:
- **Backend**: FastAPI server that loads and runs Hugging Face models
- **Frontend**: React + TypeScript SPA with a modern chat interface

## Quick Start

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

This installs the base dependencies plus FastAPI, uvicorn, and sse-starlette for the web server.

### 2. Start the Backend Server

```bash
# From the project root
python -m uvicorn server.main:app --reload --port 8000
```

The server will start at `http://localhost:8000`. You can visit `http://localhost:8000/docs` to see the API documentation.

### 3. Install Frontend Dependencies

```bash
cd web
npm install
```

### 4. Start the Frontend Dev Server

```bash
# From the web/ directory
npm run dev
```

The frontend will start at `http://localhost:5173` (Vite's default port).

### 5. Open Your Browser

Navigate to `http://localhost:5173` and start chatting!

## Features

### Chat Interface
- **Real-time streaming**: See tokens appear as they're generated
- **Message history**: Conversation history is maintained and sent with each request
- **Persistent state**: Messages and settings are saved to localStorage

### Model Selection
- Choose from recommended models or show all available models
- See model details (size, description, pros/cons)
- Models are loaded lazily and cached in memory

### Generation Parameters
- **Max Tokens**: Control the maximum length of responses (1-4096)
- **Temperature**: Adjust randomness/creativity (0.0-2.0)
  - Lower (0.0-0.5): More focused and deterministic
  - Medium (0.5-1.0): Balanced
  - Higher (1.0-2.0): More creative and random

### Performance
- Models are cached after first load
- 4-bit quantization automatically enabled when GPU + bitsandbytes available
- Streaming reduces perceived latency

## API Endpoints

### GET /api/health
Health check endpoint.

**Response:**
```json
{
  "status": "ok"
}
```

### GET /api/models
List available models.

**Query Parameters:**
- `recommended_only` (bool): If true, only return recommended models

**Response:**
```json
{
  "models": [
    {
      "name": "microsoft/phi-2",
      "size": "2.7B parameters (~5GB download, ~2GB with quantization)",
      "description": "Small but capable model, great for testing and learning",
      "recommended": true,
      "pros": ["Fast", "Small size", "Good for learning", "Runs well on CPU"],
      "cons": ["Less capable than larger models"],
      "use_cases": ["Testing", "Learning", "Simple tasks", "Low-resource environments"]
    }
  ]
}
```

### POST /api/chat/completions
Generate a chat completion (non-streaming).

**Request:**
```json
{
  "model": "microsoft/phi-2",
  "messages": [
    {"role": "user", "content": "Hello!"}
  ],
  "max_tokens": 512,
  "temperature": 0.7
}
```

**Response:**
```json
{
  "model": "microsoft/phi-2",
  "message": {
    "role": "assistant",
    "content": "Hello! How can I help you today?"
  }
}
```

### POST /api/chat/stream
Generate a streaming chat completion using Server-Sent Events (SSE).

**Request:** Same as `/api/chat/completions`

**Response:** SSE stream with events:
- `event: delta` - New token/chunk
  ```
  data: {"content": "Hello"}
  ```
- `event: done` - Generation complete
  ```
  data: {"content": ""}
  ```
- `event: error` - Error occurred
  ```
  data: {"error": "Error message"}
  ```

## Architecture

### Backend Structure
```
server/
├── main.py              # FastAPI app, CORS, routes
├── schemas.py           # Pydantic models
├── llm/
│   ├── model_manager.py # Model loading and caching
│   ├── prompting.py     # Prompt formatting
│   └── quantization.py  # Quantization config
└── routers/
    ├── models.py        # Model listing endpoint
    └── chat.py          # Chat endpoints
```

### Frontend Structure
```
web/src/
├── main.tsx            # Entry point
├── App.tsx             # Root component
├── types.ts            # TypeScript types
├── api/
│   └── client.ts       # API client functions
├── state/
│   └── useChatStore.ts # State management
├── components/
│   ├── ModelSelector.tsx
│   ├── ChatMessage.tsx
│   └── ChatInput.tsx
└── pages/
    └── Chat.tsx        # Main chat page
```

## Tips & Troubleshooting

### First Model Load is Slow
The first time you use a model, it needs to be downloaded from Hugging Face. This can take 5-30 minutes depending on the model size and your internet speed. Subsequent loads are instant as models are cached.

**Recommended first model:** `microsoft/phi-2` (smaller, faster download)

### Out of Memory Errors
If you get OOM errors:
1. Use a smaller model (phi-2 or gemma-2b)
2. Close other applications
3. Reduce `max_tokens` parameter
4. If on GPU, ensure bitsandbytes is installed for quantization

### Slow Generation
- **First generation**: Always slower due to model loading
- **CPU inference**: 5-10x slower than GPU
- **Solution**: Use smaller models or add GPU support

### Backend Not Responding
Check that:
1. Backend is running on port 8000
2. No firewall blocking localhost connections
3. Check backend logs for errors

### Frontend Can't Connect to Backend
Verify:
1. Vite proxy is configured in `vite.config.ts`
2. Backend CORS allows `http://localhost:5173`
3. Both servers are running

## Development

### Backend Development
```bash
# Run with auto-reload
python -m uvicorn server.main:app --reload --port 8000

# View API docs
open http://localhost:8000/docs
```

### Frontend Development
```bash
cd web
npm run dev
```

Hot module replacement (HMR) is enabled, so changes appear instantly.

### Building for Production
```bash
cd web
npm run build
```

The built files will be in `web/dist/`. You can serve them with any static file server.

## Advanced Usage

### Using Different Models
Edit the model list in `server/routers/models.py` to add custom models.

### Adjusting Model Cache
The ModelManager in `server/llm/model_manager.py` caches all loaded models. To unload models and free memory, restart the backend server.

### Custom Prompt Formatting
Modify `server/llm/prompting.py` to customize how prompts are formatted for different model types.

### Server-Side Sessions
Currently, chat history is maintained client-side. To implement server-side sessions, you could:
1. Add a session ID to requests
2. Store conversation history in Redis or a database
3. Implement session cleanup/expiration

## Next Steps

- Try different models and compare their outputs
- Experiment with temperature and max_tokens settings
- Fine-tune a model using the existing scripts, then add it to the web interface
- Implement additional features like:
  - System prompts
  - Conversation branching
  - Export/import conversations
  - Multi-model comparison
  - RAG (Retrieval-Augmented Generation)

