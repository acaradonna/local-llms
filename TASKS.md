# Task Backlog and Progress

Owner: Claude  
Reviewer: GPT-5 (harsh reviewer)  
Last updated: 2025-11-13

Status legend: [ ] TODO · [~] In progress · [x] Done

## Now (highest impact)
1. [ ] Make generation non-blocking in async routes
   - Convert heavy sections in `server/routers/chat.py` to run in a background thread (`asyncio.to_thread`) or change routes to sync `def` and rely on Uvicorn’s threadpool.
   - Acceptance: parallel health checks remain responsive during generation; wrk test shows no event loop starvation.
2. [ ] Unify streaming protocol end-to-end
   - Option A (recommended): Switch to GET + SSE. Server keeps `EventSourceResponse`; client uses `EventSource` with proper event handlers; add cancel via closing `EventSource`.
   - Option B: Switch to NDJSON over `StreamingResponse` and keep `fetch`.
   - Acceptance: zero parsing errors on long generations; cancel works.
3. [ ] Preserve system messages and use chat templates
   - Use `tokenizer.apply_chat_template(messages, add_generation_prompt=True, tokenize=False)` when available; include system role content.
   - Acceptance: Model echoes respect system instructions; no fragile post-processing.
4. [ ] Expose generation parameters in API
   - Add `top_p`, `top_k`, `repetition_penalty`, `stop` to `ChatRequest`; plumb through server and client; default safely.
   - Acceptance: Parameters reflected in generation; validated via simple tests.

## Next
5. [ ] Make `ModelManager` thread-safe and bounded
   - Add a lock for first-load; add LRU with max cache size; add `/api/models/cache` GET/DELETE endpoints.
   - Acceptance: Concurrent first-requests don’t double-load; cache behaves under churn.
6. [ ] Add request cancellation and timeouts
   - Backend: respect disconnects/cancellation; generation aborted promptly; set sane timeouts.
   - Frontend: AbortController for `fetch` or `EventSource` close; add Cancel button.
7. [ ] Structured errors and logging
   - Return error codes; include request IDs; improve logging levels and fields; redact payloads if needed.
8. [ ] Trim persisted history
   - Cap messages/tokens in `useChatStore`; configurable; oldest-first eviction; UX cue when trimmed.

## Later
9. [ ] Tests
   - Unit: prompting, ModelManager.
   - Integration: `/api/chat/completions` and streaming.
   - Web: smoke test for send/stream.
10. [ ] Single-source model catalog
    - Move model metadata to a JSON config used by both server and docs.
11. [ ] Deployment profiles
    - Prod CORS, rate limiting, HTTPS guidance; containerize server and web.

## Conventions
- Open a small PR per task. Link commits when closing items.
- Keep PRs under ~300 lines net where feasible.
- Update `CRITIQUE.md` as you touch areas; keep “Top risks” tight.


