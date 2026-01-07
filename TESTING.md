# Testing Guide

This document provides testing procedures for the Local LLM web interface.

## Manual Smoke Tests

### Prerequisites
1. Python dependencies installed: `pip install -r requirements.txt`
2. Node dependencies installed: `cd web && npm install`
3. At least 8GB free RAM (16GB+ recommended for 7B models)
4. Internet connection for first-time model downloads

### Test 1: Backend Health Check

**Objective**: Verify backend server starts correctly

**Steps**:
```bash
# Start backend
python -m uvicorn server.main:app --reload --port 8000
```

**Expected Results**:
- Server starts without errors
- Visit http://localhost:8000 - should see JSON response
- Visit http://localhost:8000/docs - should see API documentation
- Visit http://localhost:8000/api/health - should return `{"status": "ok"}`

### Test 2: Models Endpoint

**Objective**: Verify models listing works

**Steps**:
```bash
# With backend running
curl http://localhost:8000/api/models
```

**Expected Results**:
- Returns JSON with list of models
- Each model has: name, size, description, recommended, pros, cons, use_cases
- At least 3 recommended models present

### Test 3: Frontend Startup

**Objective**: Verify frontend builds and runs

**Steps**:
```bash
cd web
npm run dev
```

**Expected Results**:
- Vite dev server starts on http://localhost:5173
- No TypeScript compilation errors
- Browser opens to chat interface
- UI loads without console errors

### Test 4: Small Model (phi-2) - CPU Test

**Objective**: Test with small model on CPU

**Model**: `microsoft/phi-2` (2.7B parameters, ~5GB download)

**Steps**:
1. Start backend and frontend
2. Open http://localhost:5173
3. Select "microsoft/phi-2" from model dropdown
4. Send message: "What is 2+2?"
5. Wait for response

**Expected Results**:
- Model downloads on first use (may take 5-10 minutes)
- Tokens stream in real-time
- Response is coherent and answers the question
- No errors in console or backend logs
- Subsequent messages are faster (model cached)

**Performance Expectations**:
- First token: 10-30 seconds (CPU)
- Subsequent tokens: 1-3 tokens/second (CPU)
- With GPU: 10-50 tokens/second

### Test 5: Large Model (Mistral-7B) - GPU Test

**Objective**: Test with larger model (requires GPU + bitsandbytes)

**Model**: `mistralai/Mistral-7B-Instruct-v0.2` (7B parameters, ~14GB download)

**Prerequisites**:
- CUDA-capable GPU with 8GB+ VRAM
- bitsandbytes installed: `pip install bitsandbytes`

**Steps**:
1. Verify GPU available: `python -c "import torch; print(torch.cuda.is_available())"`
2. Start backend and frontend
3. Select "mistralai/Mistral-7B-Instruct-v0.2"
4. Send message: "Write a haiku about programming"
5. Wait for response

**Expected Results**:
- Model downloads on first use (may take 15-30 minutes)
- Backend logs show 4-bit quantization enabled
- Tokens stream smoothly
- Response is high quality and creative
- Memory usage ~4-6GB (with quantization)

**Performance Expectations**:
- First token: 5-15 seconds
- Subsequent tokens: 10-30 tokens/second

**If GPU not available**:
- Backend should warn about CPU inference
- Model may fail with OOM error
- This is expected behavior

### Test 6: Streaming Functionality

**Objective**: Verify real-time streaming works

**Steps**:
1. Use any model (phi-2 recommended for speed)
2. Send a message requesting a long response: "Write a detailed explanation of how neural networks work"
3. Watch the response area

**Expected Results**:
- Tokens appear incrementally, not all at once
- No visible lag or stuttering
- "Generating response..." indicator shows during generation
- Send button is disabled during generation

### Test 7: Parameter Adjustment

**Objective**: Test generation parameter controls

**Steps**:
1. Set Temperature to 0.0
2. Send: "Count from 1 to 5"
3. Note response
4. Set Temperature to 1.5
5. Send same message again
6. Compare responses

**Expected Results**:
- Temperature 0.0: Deterministic, consistent output
- Temperature 1.5: More varied, creative output
- Max tokens slider limits response length
- Parameters persist after page reload

### Test 8: State Persistence

**Objective**: Verify localStorage persistence

**Steps**:
1. Send several messages
2. Change model and parameters
3. Refresh the page
4. Check state

**Expected Results**:
- All messages are still present
- Selected model is remembered
- Parameters (temperature, max_tokens) are preserved

### Test 9: Clear Chat

**Objective**: Test chat clearing functionality

**Steps**:
1. Send several messages
2. Click "Clear Chat"
3. Confirm the dialog

**Expected Results**:
- Confirmation dialog appears
- All messages are removed
- Empty state message appears
- localStorage is cleared

### Test 10: Error Handling

**Objective**: Test error scenarios

**Test Cases**:

**A. Backend Down**
- Stop backend server
- Try to send message
- Expected: Error message displayed to user

**B. Invalid Model**
- Manually set model to non-existent one (via browser console)
- Try to generate
- Expected: Error message from backend

**C. Network Interruption**
- Start generation
- Stop backend mid-stream
- Expected: Error displayed, UI recovers gracefully

## Automated Tests (Future)

### Backend Tests
```bash
# Unit tests for model manager, prompting, etc.
pytest server/tests/

# API endpoint tests
pytest server/tests/test_api.py
```

### Frontend Tests
```bash
# Component tests
npm run test

# E2E tests with Playwright
npm run test:e2e
```

## Performance Benchmarks

### Target Metrics

**Small Models (2-3B, CPU)**:
- First token latency: < 30s
- Generation speed: > 1 token/s
- Memory usage: < 4GB

**Large Models (7B, GPU + quantization)**:
- First token latency: < 15s
- Generation speed: > 10 tokens/s
- Memory usage: < 6GB

**Frontend**:
- Initial load: < 2s
- Time to interactive: < 3s
- Streaming latency: < 100ms

## Known Issues

1. **First model load is slow**: Models must be downloaded from Hugging Face. This is expected and only happens once per model.

2. **CPU inference is slow**: 7B models on CPU are impractical. Use smaller models or add GPU support.

3. **Memory leaks**: Long conversations may accumulate memory. Restart backend if issues occur.

4. **Browser compatibility**: Tested on Chrome/Firefox. Safari may have SSE issues.

## Reporting Issues

When reporting issues, include:
1. Operating system and version
2. Python version: `python --version`
3. GPU info: `nvidia-smi` (if applicable)
4. Backend logs
5. Browser console errors
6. Steps to reproduce

