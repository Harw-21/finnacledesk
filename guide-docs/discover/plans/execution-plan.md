# Module 3b: Execution Plan

## Files to Change

### 1. `guard.py` — Add the refusal logic
Fill in `refusal_for(text, asker_id)`:
- Use regex `re.findall(r"\bE\d{3}\b", text, re.IGNORECASE)` to find all staff IDs in the message
- Normalize the asker's ID to uppercase for comparison
- If any found ID (normalized to uppercase) is not equal to the asker's ID, return a refusal dict with a plain-language title and reason
- Otherwise return `None`

This is about 10 lines of code (import re, findall, loop or any() check, return dict or None).

### 2. `agent.py` — Add the LangGraph agent
Fill in `answer(session, text, asker_id)`:
- Import `langgraph`, `types` from google.genai, and helpers from `model_tools`
- Define the state structure as a dict (or TypedDict) with keys: `session`, `asker_id`, `conversation`, `tools`, `ai_calls`, `steps`, `tool_results`, `input_tokens`, `output_tokens`, `total_tokens`, `reply`
- Write `model_step(state)`: call `call_model()` with state's conversation and tools, increment `ai_calls`, append the result's content to conversation, add an `ai_step()` to steps, sum tokens, extract text to `reply`, return updated state
- Write `tool_step(state)`: for each tool call in the last model response, call `call_tool()` (with try-except to catch errors), append a `tool_step()` to steps, store results in `tool_results`, append `tool_reply()` to conversation, return updated state
- Write `route_after_model(state)`: if `ai_calls >= MAX_AI_CALLS` or the last model result has text and no tool calls, return `END`; otherwise return `"tool_step"`
- Build the graph: `StateGraph` with two nodes (`model_step`, `tool_step`), set entry point to `model_step`, add conditional edge from `model_step` via `route_after_model`, add edge from `tool_step` back to `model_step`, compile and invoke
- Initialize state with the user's message, the session, asker_id, and the tool list from `list_tools(session)`
- Return the final state's `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, and `tool_results`

This is about 80-100 lines of code (the two steps, the routing function, the graph setup, and the return dict).

## Tests to Write

No new tests. The locked test file `tests/test_module3b.py` already covers:
- Guard refusing E012, e012, E013 when asker is E017
- Guard allowing no ID or asker's own ID
- Refused message makes no AI call
- Agent calls tool then answers
- Steps in order
- Token counts summed
- Agent stops after 4 AI calls
- Two messages in a row through the chat route

## What I Will Not Do

The module prompt says these are in the full build, not this module:
- **Conversation memory:** The agent starts fresh with each message; it doesn't remember earlier messages in the conversation
- **Questions back to the user:** If the agent doesn't have enough information, it answers from tools only or says "contact Finance team"
- **YAML allow-list:** No configuration file for which employees can ask about which data

I will suggest these as a one-line note at the end, not build them.

## Order of Work

1. Fill in `guard.refusal_for()` (simple, no dependencies)
2. Fill in `agent.answer()` (depends on understanding state flow)
3. Run the tests to verify both functions work together
4. Run the success criteria checks (`ask.py` commands and `check.py`)

This is one deliverable (the guard and agent working together), so I'll complete both functions in the code generation plan stage.
