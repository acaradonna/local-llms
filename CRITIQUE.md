# Harsh Code Review Log

Last updated: 2025-11-13

This document records blunt, high-signal critique as the code evolves. Treat every item as a mandate to improve quality, reliability, and maintainability. No ego, just better code.

## Top risks (fix these first)
- Async endpoints run heavy, blocking generation directly in event loop. `async def` routes call `model.generate` synchronously, blocking the server and starving other requests. Move generation to a thread/executor or make routes sync and let Uvicorn’s threadpool handle it.
- Streaming protocol mismatch. Server emits SSE; client uses `fetch` and hand-rolls parsing. Either switch client to `EventSource` (GET + SSE), or switch server to newline-delimited JSON over standard chunked `fetch`.
- Prompting is brittle and lossy. System messages are dropped; instruct detection is a naive substring heuristic; output extraction is hacky. Use tokenizer chat templates when available and preserve system content.
- Concurrency and memory safety are weak. `ModelManager` is a global singleton with no locking/eviction; concurrent loads can race, and memory can balloon.
- No guardrails or resource controls. No timeouts, cancellation, rate limiting, or max concurrency. A few requests can DoS the host.

## Server (FastAPI)
1. Blocking work in async routes
   - `server/routers/chat.py` performs tokenization and `model.generate` inside `async def` functions. That blocks the event loop.
   - Fix: run generation via `asyncio.to_thread` or `run_in_threadpool`, or convert routes to sync `def` and keep streaming thread for token yields.
2. Streaming implementation
   - Server uses SSE via `EventSourceResponse`, but client parses with `fetch` byte streams. This is fragile and browser-specific.
   - Pick one:
     - Proper SSE: change server to `GET /api/chat/stream`, client uses `EventSource` API; or
     - Chunked fetch: change server to `StreamingResponse` with NDJSON (one JSON object per line) and keep `fetch` parsing.
3. Prompt formatting
   - Drops `system` messages entirely. That discards critical instructions.
   - Uses `[INST]` format blindly; many tokenizers expose chat templates: `tokenizer.apply_chat_template(messages, add_generation_prompt=True, tokenize=False)`.
   - “extract after [/INST]” and “split on 'Assistant:'” are hacks; switch to prompting that doesn’t require brittle post-processing.
4. Generation params
   - Hard-coded `top_p=0.9`. Expose `top_p`, `top_k`, `repetition_penalty`, `stop` as request fields with sane defaults. Respect `do_sample` when `temperature > 0`.
   - Ensure `eos_token_id` and `pad_token_id` are always set (already partially handled).
5. ModelManager
   - No thread-safety: concurrent first-requests can load the same model twice.
   - No eviction/LRU: memory can grow unbounded as models are switched.
   - No introspection endpoints: can’t inspect or unload easily from the API.
   - Add a lock around first-load; add max cache size + LRU; add `/api/models/cache` endpoints.
6. Error handling and observability
   - Returns raw `str(e)` in 500s; define structured error codes.
   - Add request IDs, timing, and model/param tags to logs.
   - Log rate should be INFO for lifecycle, DEBUG for details; avoid logging response text length as a proxy for quality.
7. Security and safety
   - CORS is dev-only but permissive enough; ensure prod profiles restrict origins.
   - No auth/rate limiting/throttling. Add at least IP-based rate limiting and max concurrent generations.
   - Add server-side timeouts and cancellation propagation.

## Web (Vite/React/TS)
1. Streaming client
   - Parses SSE with `fetch` manually. This is error-prone (multi-line events, comments, retry semantics).
   - Either switch to `EventSource` (if keeping SSE), or change server to NDJSON and keep `fetch`.
2. State persistence
   - Unbounded `localStorage` message history; no size cap or truncate policy.
   - Add a max messages/tokens setting; trim older history.
3. UX gaps
   - No visible error banner; errors are embedded in assistant message text.
   - No cancel button/abort controller for in-flight requests.
4. Types and API contract
   - Frontend mirrors server types but doesn’t cover `stop`, `top_p`, etc. Expand when server supports them.

## Docs and scripts
- Model catalog is hard-coded in `server/routers/models.py` and duplicated in docs. Single-source it.
- `setup.sh` exists but isn’t referenced in docs/workflows; either integrate or drop.
- No testing documented; add instructions and minimal E2E.

## Testing
- No unit/integration tests.
- Add:
  - Unit tests for prompting and ModelManager.
  - Integration tests for `/api/chat/completions` and streaming.
  - Frontend smoke test for chat send/stream.

## Update cadence
- Append new issues immediately when observed.
- Close items with a one-line rationale and PR/commit reference.
- Keep the “Top risks” section ruthlessly short and current.


