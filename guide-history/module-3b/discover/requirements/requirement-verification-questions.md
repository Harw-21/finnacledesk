# Module 3b: Requirements Verification Questions

Please answer the questions below. Each has options A to D and an "Other" option. I've marked my recommended choice with ★.

After answering, I'll check that the answers form a consistent design and move on to writing the requirements.

---

## Question 1: Staff ID pattern matching

The guard needs to detect staff IDs like "E012" or "e012" in a message. How strict should the pattern be?

**A.** Match only the exact format: letter E (case-insensitive) followed by exactly 3 digits (E012, e012).  
**B.** Match any letter followed by 3 digits (E012, A123, R456).  
**C.** Match E followed by 2-4 digits to allow for future growth (E12, E012, E1234).  
**D. ★** Match only the exact format (E + 3 digits), and require word boundaries to avoid false matches in words like "BE012ND" or "FILE012".  
**E.** Other (please describe):

**Why D:** The test cases use E012, e012, E013, E017, all with 3 digits. Word boundaries prevent false positives when an ID pattern appears inside a word.

[Answer]:D

---

## Question 2: Multiple staff IDs in one message

If a message mentions multiple staff IDs (e.g., "Compare E012's and E015's claims"), how should the guard respond?

**A. ★** Refuse if any staff ID mentioned is not the asker's own.  
**B.** Refuse only if all staff IDs mentioned are different from the asker's.  
**C.** Allow it if the asker's own ID is mentioned alongside others.  
**D.** Refuse with a special message listing all the unauthorized IDs found.  
**E.** Other (please describe):

**Why A:** The simplest and safest: if you name anyone else's ID, the message is refused. This matches the guardrail "a question about another employee's claims is refused."

[Answer]:A

---

## Question 3: LangGraph state structure

The agent needs to track the conversation, AI calls, tokens, steps, and tool results. What should the state dict contain?

**A.** Only: `conversation` (list of Content), `ai_calls` (int), `done` (bool).  
**B. ★** All needed for the return value: `conversation`, `ai_calls`, `steps`, `tool_results`, `input_tokens`, `output_tokens`, `total_tokens`, `reply`.  
**C.** Minimal state plus a `result` dict that gets filled in at the end.  
**D.** Separate state classes using TypedDict for type safety.  
**E.** Other (please describe):

**Why B:** The function must return reply, steps, ai_calls, tokens, and tool_results. Keeping them in state makes it easy to build them incrementally and return them at the end.

[Answer]: B

---

## Question 4: When to end the graph

The agent should stop when the model gives a text answer, or when 4 AI calls have been made. How should the routing edge decide?

**A.** Check only if `ai_calls >= MAX_AI_CALLS`; always return to model if tools were called.  
**B. ★** End if `ai_calls >= MAX_AI_CALLS` OR if the last AI response has text and no tool calls; otherwise continue.  
**C.** End only when the model returns text, ignoring the AI call limit (trust the model to stop).  
**D.** Add a third "limit_reached" node that returns a special message when stopping at the limit.  
**E.** Other (please describe):

**Why B:** This enforces the 4-call limit and also stops naturally when the model answers. The model might return text in its first call (if no tools are needed), so we check both conditions.

[Answer]: B

---

## Question 5: Handling tool call errors

If `call_tool()` raises an error (e.g., the MCP server is down), what should the tool step do?

**A. ★** Catch the error and pass it to the model as an error result, so the model can respond or retry with a different tool.  
**B.** Let the error propagate to the caller; handler.py will catch it and return "Sorry, something went wrong."  
**C.** Return an empty result and log the error silently.  
**D.** End the graph immediately with a partial result.  
**E.** Other (please describe):

**Why A:** The given `tool_reply()` already handles errors: "response = {'error': str(result)} if isinstance(result, Exception)". So we catch errors, store them, and let the model see them. This matches the pattern in model_tools.py.

[Answer]: A

---

## Question 6: Initial conversation content

The agent starts with the user's message. Should we include the system instruction here, or rely on `call_model()` to add it?

**A.** Add the system instruction as a "system" role Content at the start of the conversation.  
**B. ★** Start with only the user's message; `call_model()` already adds the system instruction via `GenerateContentConfig`.  
**C.** Add a system message and also let `call_model()` add its own (redundant but explicit).  
**D.** Pass the system instruction as part of the user's message text.  
**E.** Other (please describe):

**Why B:** Looking at model_tools.py, `call_model()` already sets `system_instruction=SYSTEM_INSTRUCTION` in the config. Adding it to the conversation list would duplicate it. The docstring in agent.py also says to start with just the user's message.

[Answer]: B

---

## Assumptions

1. **Tool results are always JSON-serializable:** The `call_tool()` function returns Python data from JSON, so we can store it directly in `tool_results` without further processing.

2. **LangGraph version 1.2.16 is correct:** I will use the pinned version as instructed and not upgrade.

3. **The MCP session is passed through state:** Since `answer()` receives `session` as a parameter, I'll include it in the state so the tool step can call `call_tool(session, ...)`.

4. **Steps are dicts, not objects:** The existing code (handler.py, model_tools.py) uses dicts like `{"kind": "ai", "title": "...", ...}`, so I'll continue that pattern.

5. **No threading or async complications in LangGraph:** The LangGraph steps are async functions, which is fine since `answer()` is already async.

6. **Case-insensitive ID matching:** The tests include both "e012" and "E012", so the guard's regex should be case-insensitive.

---

Please fill in your answers above, and I'll proceed to write the requirements document.
