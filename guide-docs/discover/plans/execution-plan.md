# Execution Plan - Module 1: The Gemini Call

## What Will Change

### File to modify: `gemini_client.py`
**Current state:** The function body only has `raise NotImplementedError("Module 1: fill in call_gemini()")`.

**Changes:**
1. Replace the `NotImplementedError` with the actual implementation
2. Add a helper function `_make_gemini_call()` decorated with tenacity's retry logic
3. Keep everything else unchanged: imports, MODEL_NAME, GeminiAPIError class, @traceable decorator

**Why this file:** This is the only file the module prompt allows me to change. All other files (handler.py, main.py, ask.py, check.py, tests/) are given and locked.

## Work Units

### Unit 1: Implement `call_gemini()` function body
**What it does:**
- Measure start time for duration calculation
- Create a helper function `_make_gemini_call()` that creates the Gemini client and calls `generate_content()`
- Decorate the helper with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- Catch all exceptions after 3 retries and raise `GeminiAPIError` 
- Extract the reply text, map token count field names, calculate duration
- Return the dict with `reply`, `usage_metadata`, and `duration` keys

**Why a helper function:** Tenacity's retry decorator works cleanly on a function. The outer `call_gemini()` measures total duration and handles the final error conversion, while the inner helper focuses on making the call and can be retried.

## Tests

### Test 1: Unit tests with fake Gemini
Run `uv run pytest tests/test_module1.py` to verify:
- The function returns Gemini's answer text
- Token counts are read from the response (not fabricated)
- The question and system instruction are sent correctly
- Duration is measured and returned
- Failures trigger retries (1 failure → 2nd attempt succeeds)
- After 3 failures, GeminiAPIError is raised

**Expected:** All 7 tests pass, 1 skipped (the live test)

### Test 2: Live call through CLI
Run `uv run ask.py "What is FinnacleDesk?" --as E012` to test with the real Gemini API.

**Expected:** JSON output with:
- `reply`: non-empty answer from Gemini
- `usage`: includes `input_tokens`, `output_tokens`, `total_tokens` all > 0
- `steps`: shows "Asked Gemini" with token count

### Test 3: Full system check
Run `uv run check.py` to verify all 7 checks pass, including:
- Environment settings loaded
- Chat page serves
- Endpoints respond correctly
- Gemini API answers test question
- LangSmith tracing configured
- Handler function works

**Expected:** "7/7 checks passed"

## What I Will Not Do

- **Not changing locked files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py` stay exactly as they are
- **Not adding libraries:** All needed imports are already present
- **Not changing config:** `pyproject.toml`, `.env` structure unchanged
- **Not adding features:** No logging configuration changes, no extra error handling beyond the requirements, no optimization

## Explanation for Students

**Why retry logic?** AI services sometimes get overloaded. Instead of failing immediately, we wait a moment and try again. The exponential backoff (1 sec, then 2 sec) gives the service time to recover without hammering it.

**Why measure duration?** FinnacleDesk shows employees how long each request took. This includes retry time because that's how long they actually waited.

**Why map token count field names?** Gemini's API uses `prompt_token_count` but the rest of FinnacleDesk expects `input_tokens`. We translate at the boundary so the rest of the code uses consistent names.

**Why a helper function?** Separating retry logic (in the helper) from duration measurement and error handling (in the main function) makes the code easier to understand. Each function has one clear job.
