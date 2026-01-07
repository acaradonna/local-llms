# Quick Reference Card

## Starting the Web Interface

### Option 1: Automatic (Recommended)
```bash
./start_web.sh
```

### Option 2: Manual
```bash
# Terminal 1 - Backend
python -m uvicorn server.main:app --reload --port 8000

# Terminal 2 - Frontend
cd web && npm run dev
```

Then open: http://localhost:5173

## Common Commands

### Backend

```bash
# Start backend server
python -m uvicorn server.main:app --reload --port 8000

# Start backend (production mode, no reload)
python -m uvicorn server.main:app --host 0.0.0.0 --port 8000

# View API documentation
open http://localhost:8000/docs

# Health check
curl http://localhost:8000/api/health

# List models
curl http://localhost:8000/api/models
```

### Frontend

```bash
# Install dependencies (first time)
cd web && npm install

# Start dev server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Lint code
npm run lint
```

### Original CLI Scripts

```bash
# Interactive chat (terminal)
python scripts/chat.py --model microsoft/phi-2

# One-off generation
python scripts/generate.py --prompt "Hello world"

# Check hardware
python scripts/check_hardware.py

# List available models
python scripts/list_models.py --detailed
```

## Recommended Models

### For Testing / CPU
- `microsoft/phi-2` (2.7B, ~5GB)
- `google/gemma-2b` (2B, ~4GB)

### For Production / GPU
- `mistralai/Mistral-7B-Instruct-v0.2` (7B, ~14GB)
- Requires GPU + bitsandbytes

## Default Parameters

- **Model**: microsoft/phi-2
- **Max Tokens**: 512
- **Temperature**: 0.7

## Ports

- Backend: 8000
- Frontend: 5173

## File Locations

- Backend code: `server/`
- Frontend code: `web/src/`
- Model cache: `~/.cache/huggingface/`
- Chat history: Browser localStorage

## Troubleshooting

### Backend won't start
```bash
# Check if port is in use
lsof -i :8000

# Install dependencies
pip install -r requirements.txt
```

### Frontend won't start
```bash
# Install dependencies
cd web && npm install

# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

### Model download slow
- First download takes 5-30 minutes
- Models cached in `~/.cache/huggingface/`
- Subsequent loads are instant

### Out of memory
- Use smaller model (phi-2 or gemma-2b)
- Close other applications
- Restart backend to clear cache

### Streaming not working
- Check browser console for errors
- Verify backend is running
- Try Chrome/Firefox (Safari may have issues)

## Documentation

- **User Guide**: WEB_INTERFACE.md
- **Testing**: TESTING.md
- **Implementation**: IMPLEMENTATION_SUMMARY.md
- **Quick Start**: QUICKSTART.md

## Support

Check existing scripts for examples:
- `scripts/chat.py` - Terminal chat
- `scripts/generate.py` - Text generation
- `scripts/list_models.py` - Model catalog

