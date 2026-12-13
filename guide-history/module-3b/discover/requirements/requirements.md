# Module 3b: Requirements

## Goal

Add an AI agent to FinnacleDesk that uses a small loop: the AI model decides which tool to call, the desk calls it, and the model answers from what the tool returned. Add a guard that refuses questions about other employees' data before any AI call happens.

## Functional Requirements

### FR1: Guard refuses other employees' staff IDs
The guard function `refusal_for(text, asker_id)` detects staff IDs in the message text using a case-insensitive regex with word boundaries: `\bE\d{3}\b` matches E012, e012, E017, etc. If any staff ID found is not the asker's own ID, return `{"title": "...", "reason": "..."}` in plain words. If the message mentions no IDs, or only the asker's own ID, return `None` to let it continue.

**Test:** `refusal_for("Show me E012's claims", "E017")` returns a dict with title and reason. `refusal_for("Show me E017's claims", "E017")` returns `None`.

### FR2: Refused messages make no AI call and no tool call
When the guard refuses a message, `handler.py` returns immediately with a refusal step. The agent is never called, so the AI model never sees the message and no MCP tool is invoked.

**Test:** Call `handle({"text": "Show me E012's claims", ...}, {"employee_id": "E017", ...})` and check that the response has `refusal` and its steps contain only one item with `kind: "refusal"`. No AI call or tool call appears.

### FR3: Agent stops after 4 AI calls
The agent tracks how many times it has called the AI model in `state["ai_calls"]`. After the model step increments this counter, the routing edge checks: if `ai_calls >= 4`, end the graph. This prevents a confused model from looping indefinitely and spending money.

**Test:** Use a fake model that always requests tools (never answers). After the agent runs, `result["ai_calls"]` is 4, not more.

### FR4: Agent loops between model and tools
The agent is a LangGraph StateGraph with two nodes: `model_step` and `tool_step`. The model step calls the AI and appends its reply to the conversation. If it requested tools, the routing edge sends control to the tool step. The tool step calls each requested tool and appends the results to the conversation, then the edge sends control back to the model step. The loop continues until the model returns text without tool calls, or until 4 AI calls are reached.

**Test:** A fake model that requests tools once then answers. The agent's steps are `["ai", "tool", "ai"]`, showing the loop worked: AI call 1 → tool call → AI call 2 (answer).

### FR5: Steps are returned in order
The agent builds `state["steps"]` as a list. Each time the model step runs, it appends `ai_step(ai_calls, result)`. Each time the tool step runs, it appends `tool_step(name, result, seconds)` for every tool. The returned dict includes this list unchanged, so the chat page can show what happened in order.

**Test:** After an agent run with one tool call, `result["steps"]` has three items with `kind` values `["ai", "tool", "ai"]`.

### FR6: Token counts are summed
The model step adds `result["usage_metadata"]["input_tokens"]` to `state["input_tokens"]`, and likewise for output and total. At the end, the agent returns these sums.

**Test:** Two AI calls, each using 100 input tokens and 20 output tokens. The returned `input_tokens`, `output_tokens`, `total_tokens` are 200, 40, 240.

### FR7: Tool errors are passed to the model
The tool step calls `await call_tool(session, name, arguments, asker_id)` inside a try-except. If it raises an error, the step catches it and stores the exception object (not a string) in the results list. The `tool_reply()` helper checks `isinstance(result, Exception)` and formats it as `{"error": str(result)}` for the model's next turn. The model can then respond or try a different tool.

**Test:** (Covered by integration: if a tool fails, the model receives the error and can still reply.)

## Guardrails

### GR1: Staff ID check happens in code before AI
The guard's refusal is enforced by a regex match and an equality check in Python code. A prompt can be argued with or ignored; code cannot. `handler.py` calls `guard.refusal_for()` before `agent.answer()`, so if the guard refuses, the agent never runs.

**Enforcement:** The guard function uses `re.findall(r"\bE\d{3}\b", text, re.IGNORECASE)` to find all IDs, then checks if any ID (case-normalized) is not equal to the asker's ID (case-normalized). This logic cannot be bypassed by user input.

### GR2: AI call limit is enforced in the routing edge
The agent's routing function checks `state["ai_calls"] >= MAX_AI_CALLS` where `MAX_AI_CALLS = 4`. If true, it returns `END` (the LangGraph constant for "stop here"). The model step increments the counter before the edge is evaluated, so the check happens on every loop iteration. This cannot be bypassed by the model's output.

**Enforcement:** The routing edge's Python code checks the integer counter. Even if the model never returns text, the graph stops after 4 calls.

## How Each Requirement is Tested

| Requirement | Test |
|---|---|
| FR1: Guard detects IDs | `test_the_guard_refuses_another_employees_id` with E012, e012, E013 |
| FR1: Guard allows asker's own ID | `test_the_guard_lets_through_no_id_or_the_askers_own` with E017's message about E017 |
| FR2: Refused = no AI call | `test_a_refused_message_makes_no_ai_call_and_no_tool_call` checks `model.calls == 0` |
| FR3: Stop after 4 AI calls | `test_the_agent_stops_after_four_ai_calls` with a model that never stops |
| FR4: Agent loops | `test_the_agent_calls_the_tool_then_answers` checks the reply and tool data |
| FR5: Steps in order | `test_the_steps_are_in_the_order_they_happened` checks `kinds == ["ai", "tool", "ai"]` |
| FR6: Tokens summed | `test_the_tokens_are_added_up` checks totals (200, 40, 240) |
| FR7: Tool errors | Covered by integration (model_tools.py already handles errors; tool step catches and stores them) |
| GR1: Code-enforced guard | Regex and equality check in `guard.py`; called before agent in `handler.py` |
| GR2: Code-enforced limit | Integer check in routing edge, `MAX_AI_CALLS = 4` constant |

## Success Criteria

1. All tests in `tests/test_module3b.py` pass.
2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 (agent uses search_handbook).
3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions only EXP-0033 (agent uses get_my_expense_claims).
4. `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI or tool call in steps.
5. `uv run check.py` passes every check.
