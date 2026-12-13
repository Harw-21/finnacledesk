# Requirements: Module 3a - Expense Claims Tool

## Goal

Add a tool `get_my_expense_claims` to the MCP server that returns the expense claims of the employee who is calling it, so the desk can answer questions such as "What is the status of my claims?" or "How much did I claim last month?"

## Functional Requirements

**FR1: Return only the calling employee's claims**  
The tool reads `data/expense_claims.csv`, filters rows where `employee_id` matches the asker, and returns them as a JSON list of objects. Each object has all nine CSV fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are strings in YYYY-MM-DD format, and amounts are JSON numbers representing rupees.

**FR2: Order claims newest first**  
The tool sorts the filtered claims by `expense_date` descending, so the most recent claim appears first in the list.

**FR3: Return an empty list when there are no claims**  
If the asker has no claims, or if the asker's employee ID is not in `employees.csv`, the tool returns `[]`. This is not an error: it means "you have no claims."

**FR4: Get the asker from the request's metadata**  
The tool reads `asker_id` from `ctx.request_context.meta.asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`. The desk sets this; the AI model never sees it. If `asker_id` is missing, the tool raises an error that says the asker is required.

**FR5: Accept no input parameters**  
The tool's input schema has no fields. A Pydantic model with no attributes enforces this. The model cannot pass an employee ID, so it cannot ask for another employee's claims.

**FR6: Log each call**  
The tool logs to standard error (not standard output, which would break the MCP protocol) with the asker's ID, following the pattern of `search_handbook`.

## Guardrails

**G1: An employee must never see another employee's claims**  
The tool enforces this in three ways:

1. **The tool accepts no input.** The model writes a tool's arguments, so the tool gives it no way to specify an employee ID.
2. **The asker comes from `_meta`, set by the desk**, which gets it from the user's authentication. The model never sees or sets `_meta`.
3. **The tool filters claims by `asker_id` before returning them.** Even if the CSV is read in full, only matching rows go into the response.

Code enforcement: The Pydantic input model has no fields, and the tool's filter is `if row["employee_id"] == asker_id`.

**G2: The MCP protocol must not break**  
MCP servers communicate over standard output. A single `print()` to stdout breaks the connection. Code enforcement: all logging uses `logger.info()` or `logger.error()`, which write to stderr by default in Python's logging module.

**G3: A missing CSV file is an error, not an empty result**  
If `data/expense_claims.csv` is missing or unreadable, the tool raises an exception so the desk knows the deployment is broken. Code enforcement: the tool opens the file without catching `FileNotFoundError`.

## How Each Requirement Will Be Tested

- **FR1, FR3, G1:** `test_an_employee_sees_only_their_own_claims()` calls the tool as E017 and asserts the result is `[{"claim_id": "EXP-0033", ...}]`, with no claims from E012, E013, E014, or E016.
- **FR2:** `test_claims_come_newest_first()` calls the tool as E012, who has two claims, and asserts the order is `["EXP-0031", "EXP-0027"]` (expense dates 2026-12-02 before 2026-11-20).
- **FR1:** `test_each_claim_has_the_described_fields()` asserts all nine fields are present and `expense_date` is `"2026-12-07"` in YYYY-MM-DD format.
- **FR3:** `test_an_unknown_employee_gets_no_claims()` calls the tool as E999 and asserts the result is `[]`.
- **FR4:** `test_a_call_with_no_asker_is_refused()` calls the tool without `_meta` and asserts `result.isError` is true and the error message mentions "asker".
- **FR5:** `test_the_tool_takes_no_inputs()` reads the tool's `inputSchema` and asserts `properties` is empty.
- **FR6:** Manual check: run `uv run tools_check.py --as E017` and confirm the server logs "get_my_expense_claims called by E017" to stderr (visible in the terminal).
- **G2:** All tests run successfully, which proves the MCP connection did not break.
- **G3:** Not tested in this module's locked tests. If you delete `data/expense_claims.csv` and run `uv run tools_check.py --as E017`, the tool will raise `FileNotFoundError`, and the desk will see the tool call failed.
