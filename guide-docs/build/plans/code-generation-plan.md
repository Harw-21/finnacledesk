# Module 3b: Code Generation Plan

## guard.py — Implement refusal_for()

- [x] Import `re` module at the top of the file
- [x] Find all staff IDs in the text using `re.findall(r"\bE\d{3}\b", text, re.IGNORECASE)`
- [x] Normalize the asker's ID to uppercase for comparison
- [x] Check if any found ID (normalized to uppercase) is not equal to the asker's ID
- [x] If yes, return `{"title": "Access denied", "reason": "You can only ask about your own expense claims."}`
- [x] If no unauthorized IDs found, return `None`

## agent.py — Implement answer()

### Imports and constants
- [x] Import `from langgraph.graph import StateGraph, END`
- [x] Import `from google.genai import types`
- [x] Import `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Import `import time` for timing tool calls
- [x] Keep the existing `MAX_AI_CALLS = 4` constant

### State initialization
- [x] Create initial state dict with keys: `session`, `asker_id`, `conversation`, `tools`, `ai_calls`, `steps`, `tool_results`, `input_tokens`, `output_tokens`, `total_tokens`, `reply`
- [x] Set `conversation` to a list with one Content: `[types.Content(role="user", parts=[types.Part(text=text)])]`
- [x] Get tools list with `await list_tools(session)`
- [x] Initialize counters to 0: `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`
- [x] Initialize empty lists: `steps`, `tool_results`
- [x] Initialize `reply` to empty string

### model_step function
- [x] Define `async def model_step(state: dict) -> dict`
- [x] Call `result = await call_model(state["conversation"], state["tools"])`
- [x] Increment `state["ai_calls"] += 1`
- [x] Append `result["content"]` to `state["conversation"]`
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Add tokens: `state["input_tokens"] += result["usage_metadata"]["input_tokens"]`, same for output and total
- [x] Set `state["reply"] = result["text"]` (may be empty if only tool calls)
- [x] Store `state["last_tool_calls"] = result["tool_calls"]` for the routing function
- [x] Return `state`

### tool_step function
- [x] Define `async def tool_step(state: dict) -> dict`
- [x] Create empty list `calls_and_results = []`
- [x] For each `call` in `state["last_tool_calls"]`:
  - [x] Record start time: `start = time.time()`
  - [x] Try to call tool: `result = await call_tool(state["session"], call.name, call.args, state["asker_id"])`
  - [x] In except block, catch `Exception as e` and set `result = e`
  - [x] Calculate `seconds = round(time.time() - start, 2)`
  - [x] Append `{"name": call.name, "data": result}` to `state["tool_results"]`
  - [x] Append `tool_step(call.name, result, seconds)` to `state["steps"]`
  - [x] Append `(call, result)` to `calls_and_results`
- [x] Append `tool_reply(calls_and_results)` to `state["conversation"]`
- [x] Return `state`

### Routing function
- [x] Define `def route_after_model(state: dict) -> str`
- [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return `END`
- [x] If `state["reply"]` is not empty and `state["last_tool_calls"]` is empty, return `END`
- [x] Otherwise return `"tool_step"`

### Build and run the graph
- [x] Create graph: `graph = StateGraph(dict)`
- [x] Add nodes: `graph.add_node("model_step", model_step)` and `graph.add_node("tool_step", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model_step")`
- [x] Add conditional edge: `graph.add_conditional_edges("model_step", route_after_model, {END: END, "tool_step": "tool_step"})`
- [x] Add edge from tool back to model: `graph.add_edge("tool_step", "model_step")`
- [x] Compile: `app = graph.compile()`
- [x] Invoke with initial state: `final_state = await app.ainvoke(initial_state)`

### Return the result
- [x] Return dict with: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results` from final_state

## Verification after code is written

- [x] Run `uv run pytest tests/test_module3b.py` and confirm all tests pass
- [ ] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [ ] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033 only
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify refusal with no AI or tool call
- [ ] Run `uv run check.py` and confirm all checks pass
