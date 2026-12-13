# Execution Plan: Module 3a

## Files to Add or Change

**1. `finnacle_mcp_server/server.py`** (change)
- Add a Pydantic model `GetMyExpenseClaimsInput` with no fields, to enforce that the tool accepts no input.
- Add the `@mcp.tool()` function `get_my_expense_claims(ctx: Context) -> str` that:
  - Reads the asker from `ctx.request_context.meta` using `getattr()`.
  - Raises an error if the asker is missing.
  - Reads and parses `data/expense_claims.csv`.
  - Filters rows where `employee_id` equals the asker.
  - Sorts by `expense_date` descending.
  - Returns the result as JSON.
  - Logs the call to stderr.
- The function goes below the existing `# Module 3a: add the get_my_expense_claims tool below this line.` comment.

No other application files change. The locked test file `tests/test_module3a.py` does not change.

## Tests to Write

No new test files. The locked tests in `tests/test_module3a.py` already cover:
- The tool exists and is listed by the MCP server.
- An employee sees only their own claims (E017 sees EXP-0033 only).
- Claims come newest first (E012's claims are EXP-0031, EXP-0027 in that order).
- Each claim has all nine fields with the correct format.
- The tool takes no inputs (the input schema has no properties).
- A call with no asker is refused with an error.
- An unknown employee gets an empty list.

## What We Will Not Do

- **No user stories.** The module prompt does not ask for them.
- **No caching of CSV data.** The tool reads the file on every call. For six claims, this is fast and simple.
- **No validation of employee existence.** If the asker is E999, the tool returns `[]` (no claims found), not an error.
- **No transformation of field names or values.** The tool returns CSV columns as they are: `decided_by` might be an empty string, `amount` is a number, dates are YYYY-MM-DD strings.
- **No changes to `mcp_runtime.py`, `handler.py`, or the desk's chat route.** This module only adds the tool; Module 3b will integrate it into the agent.
