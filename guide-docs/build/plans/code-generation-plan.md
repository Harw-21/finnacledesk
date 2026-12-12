# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Create the retry-decorated helper function
- [x] Define `_make_gemini_call(message_text: str, system_instruction: str)` inside `call_gemini()` as a nested function
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] Inside the helper: create Gemini client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content()` with `model=MODEL_NAME`, `contents=message_text`, and `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Return the response object

**Why nested:** The helper needs access to the parameters but should be decorated for retry. Nesting keeps it private to `call_gemini()`.

### Step 2: Implement the main function body
- [x] Record the start time with `time.time()`
- [x] Wrap the helper call in a try-except block
- [x] In the try block: call `response = _make_gemini_call(message_text, system_instruction)`
- [x] In the except block: catch all exceptions, log at error level, and raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`

**Why this structure:** Tenacity will retry the helper up to 3 times. If all fail, it re-raises the last exception, which we catch and convert to our custom error.

### Step 3: Extract and format the response data
- [x] Get the reply text: `reply_text = response.text if response.text else ""`
- [x] Extract token counts from `response.usage_metadata`
- [x] Create the usage_metadata dict with mapped names: `{"input_tokens": prompt_token_count, "output_tokens": candidates_token_count, "total_tokens": total_token_count}`
- [x] Calculate duration: `duration = time.time() - start_time`

**Why map field names:** The handler and tests expect `input_tokens` and `output_tokens`, but Gemini's API provides `prompt_token_count` and `candidates_token_count`.

### Step 4: Return the result dict
- [x] Return a dict with three keys: `reply`, `usage_metadata`, `duration`
- [x] Ensure the structure matches what the tests and handler expect

**Why this structure:** The `@traceable` decorator reads `usage_metadata` from the return dict to send token counts to LangSmith. The handler reads all three fields to build the response.

### Step 5: Verify the implementation
- [x] Check that the `@traceable` decorator line above the function is unchanged
- [x] Verify no API key appears in the code (only `os.getenv("GEMINI_API_KEY")`)
- [x] Confirm all imports are already present (no new imports needed)
- [x] Check that the docstring remains unchanged

## Testing Checklist

After code is written:
- [x] Run `uv run pytest tests/test_module1.py` - expect all 7 tests to pass, 1 skipped
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012` - expect reply with token counts > 0
- [x] Run `uv run check.py` - expect 7/7 checks passed

## Code Safety Checks

Before presenting:
- [x] No hardcoded API keys or secrets
- [x] Only `gemini_client.py` modified
- [x] No changes to imports, MODEL_NAME, GeminiAPIError, or @traceable line
- [x] Token counts come from response, never calculated or estimated
