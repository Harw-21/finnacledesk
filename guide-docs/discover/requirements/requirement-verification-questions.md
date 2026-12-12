# Requirement Verification Questions - Module 1

## Question 1: Retry behavior on different error types
When the Gemini API call fails, should we retry on **all** exceptions, or only on specific error types like rate limits or server errors?

**Options:**
- A. Retry on all exceptions (RuntimeError, ValueError, network errors, etc.)
- B. Retry only on network/server errors (5xx status codes, timeouts)
- C. Retry only on specific Gemini API errors (rate limit, overload)
- **D. Follow the test's pattern: retry on any exception during generate_content() [RECOMMENDED]**

**Why D:** The test `test_a_failure_is_retried` shows `RuntimeError("503 The model is overloaded")` being retried successfully. This suggests we should retry broadly and let tenacity handle it, since temporary issues can appear as various exception types.

[Answer]:D. Follow the test's pattern: retry on any exception during generate_content()

---

## Question 2: What to log during retries
Should the function log each retry attempt, or stay quiet until it either succeeds or gives up?

**Options:**
- A. Log each attempt and failure at INFO level
- **B. Log each failure at WARNING level, success at INFO level [RECOMMENDED]**
- C. Only log the final GeminiAPIError when all retries fail
- D. No logging at all (let the caller handle it)

**Why B:** Warnings help with debugging intermittent issues without cluttering logs during normal operation. The existing code already has a logger configured.

[Answer]:B. Log each failure at WARNING level, success at INFO level

---

## Question 3: Empty response handling
If Gemini returns a response object but `response.text` is empty or None, should we:

**Options:**
- A. Raise an exception and retry
- **B. Return an empty string in the "reply" field [RECOMMENDED]**
- C. Raise GeminiAPIError immediately
- D. Use a default message like "No response"

**Why B:** The docstring says return `reply: the answer's text ("" if there is none)`, suggesting empty strings are valid. The handler can decide how to present it.

[Answer]:B. Return an empty string in the "reply" field 

---

## Question 4: Duration measurement
Should the duration include only the successful API call time, or the total time including all retries?

**Options:**
- A. Only the final successful call
- **B. Total time from function start to successful return, including all retries [RECOMMENDED]**
- C. Sum of all individual attempt durations
- D. Average duration per attempt

**Why B:** The docstring says "the seconds the call took, including any retries." This gives the caller a true measure of how long the user waited.

[Answer]:B. Total time from function start to successful return, including all retries 

---

## Question 5: GeminiAPIError message content
When all 3 attempts fail, what should the GeminiAPIError message contain?

**Options:**
- **A. A short, generic message like "Gemini API unavailable after 3 attempts" [RECOMMENDED]**
- B. The specific error message from the last failed attempt
- C. A technical message with retry details
- D. All error messages from all 3 attempts

**Why A:** The rule says "raise GeminiAPIError with a short message." The handler already converts this to a user-friendly message, so technical details aren't needed. A simple message is enough for logging.

[Answer]:A. A short, generic message like "Gemini API unavailable after 3 attempts

---

## Question 6: Token count field names
The response's `usage_metadata` has `prompt_token_count`, `candidates_token_count`, and `total_token_count`, but the return dict needs `input_tokens`, `output_tokens`, and `total_tokens`. Should I:

**Options:**
- **A. Map the field names: prompt → input, candidates → output, keep total [RECOMMENDED]**
- B. Return the original field names as-is
- C. Return both sets of names
- D. Other (please describe)

**Why A:** The test `test_it_returns_the_real_token_counts` checks for `{"input_tokens": 12, "output_tokens": 5, "total_tokens": 17}`, and the handler expects `tokens["input_tokens"]`. The names need to be mapped.

[Answer]:A. Map the field names: prompt → input, candidates → output, keep total 

---

## Assumptions

Based on the code and tests, I'm assuming:

1. **The API key is always present in `.env`**: The tests set it, and check.py verifies it. I won't add extra validation for a missing key (let the Gemini SDK raise its own error).

2. **Tenacity handles the retry decorator**: I'll use `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` as a decorator on a helper function that makes the call.

3. **The response object always has `usage_metadata`**: The Gemini API documentation and tests show this field is always present on successful responses. I won't add extra checks for missing metadata.

4. **The LangSmith @traceable decorator works with the dict return**: It reads `usage_metadata` from the returned dict automatically, as the comment says.

5. **Network setup is correct**: I won't add proxy configuration or connection pooling. The existing imports and environment are sufficient.

Please answer the questions above by filling in `[Answer]:` with your choice (A, B, C, D, or Other with details), or just say "Use all recommendations" if the recommended options work for you.
