# Requirements - Module 1: The Gemini Call

## Goal

Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can ask Google's Gemini model a question, get back the answer with accurate token counts for cost tracking, and handle temporary service failures by retrying.

This function is the bridge between the help desk and the AI: every employee message goes through it, and every token count LangSmith reports comes from what it returns.

## Functional Requirements

### FR1: Call Gemini with the question and system instruction
Create a Gemini client using the API key from the environment (`GEMINI_API_KEY`), then call `client.models.generate_content()` with:
- `model=MODEL_NAME` (the constant already defined)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (tells Gemini who it is)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the call structure.

### FR2: Return the answer text
Extract `response.text` from Gemini's response and return it in a dict as `reply`. If the response has no text (empty or None), return an empty string `""`.

**Test:** `test_it_returns_the_answer` checks that the reply field contains Gemini's answer text.

### FR3: Return real token counts
Read the token counts from `response.usage_metadata`:
- `prompt_token_count` → return as `input_tokens`
- `candidates_token_count` → return as `output_tokens`  
- `total_token_count` → return as `total_tokens`

Return these in a nested dict as `usage_metadata` with the mapped field names. Never estimate or calculate these numbers: they come directly from Gemini's response.

**Test:** `test_it_returns_the_real_token_counts` checks the exact field names and that they're read from the response.

### FR4: Return the duration
Measure the total time from when the function starts until it returns successfully, including any retries and their wait times. Return this as `duration` in seconds (a float or int).

**Test:** `test_it_reports_how_long_the_call_took` verifies the duration field exists and is non-negative.

### FR5: Retry on failure
If the API call raises any exception, wait a bit and try again. Use tenacity to retry up to 3 attempts total (not 3 retries after the first attempt, but 3 attempts counting the first one). Wait exponentially longer between attempts: `wait_exponential(multiplier=1, min=1, max=4)` gives about 1 second, then 2 seconds.

**Test:** `test_a_failure_is_retried` verifies that one failure leads to a second attempt that succeeds.

### FR6: Raise GeminiAPIError after 3 failed attempts
If all 3 attempts fail, raise `GeminiAPIError` with a short message like "Gemini API unavailable after 3 attempts". The handler catches this and shows the employee a friendly message.

**Test:** `test_it_gives_up_after_three_attempts` checks that exactly 3 attempts are made before raising the error.

## Guardrails

### GR1: The API key never appears in code or logs
The key is read from `os.getenv("GEMINI_API_KEY")` and passed directly to the Gemini client. It must never be printed to stdout/stderr, written to a file, or included in log messages. The existing logger is configured; use it for status messages but not the key itself.

**Test:** At Finish stage, `git diff --cached --name-only | xargs grep -lsE "AIza..."` will search staged files for key patterns.

### GR2: Token counts are never fabricated
The counts must come from `response.usage_metadata` exactly as Gemini reports them. Never use dummy values, estimates, or calculations. If Gemini doesn't provide metadata, that's an error (though the API always provides it on success).

**Test:** `test_it_returns_the_real_token_counts` asserts the counts match the fake response's metadata exactly.

### GR3: Keep the given structure
The imports, `MODEL_NAME`, `GeminiAPIError` class, and `@traceable` decorator line stay as written. The library versions in `pyproject.toml` are not changed. Only the body of `call_gemini()` (after the docstring) is new code.

**Test:** Manual inspection at Code and test run stage.

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module1.py` runs 7 tests with a fake Gemini client. All must pass (the 8th test marked `@pytest.mark.live` is skipped unless `RUN_LIVE=1`).

2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` sends a real question to Gemini and prints the JSON response. The output must include a non-empty reply and token counts > 0.

3. **Full check:** `uv run check.py` runs all 7 system checks including calling `call_gemini()` with a live request. Every line must show PASS.

4. **Key safety:** At Finish, the key check on staged files must find nothing.
