# Code Generation Plan: Module 3a

This plan has checkboxes for each step. I'll tick each one as I complete it.

## Steps

- [x] **Step 1:** Add the import for `csv` module at the top of `server.py` (after the existing imports).

- [x] **Step 2:** Add the import for `Path` from `pathlib` at the top of `server.py`.

- [x] **Step 3:** Create the Pydantic input model `GetMyExpenseClaimsInput` as an empty class (no fields), placed after the existing `SearchHandbookInput` model.

- [x] **Step 4:** Write the `get_my_expense_claims` function with the `@mcp.tool()` decorator, placed below the comment `# Module 3a: add the get_my_expense_claims tool below this line.`

- [x] **Step 5:** Inside the function, read the asker from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`.

- [x] **Step 6:** If the asker is `None`, raise a `ValueError` with message "asker_id is required in request metadata".

- [x] **Step 7:** Log the call with `logger.info("get_my_expense_claims called by %s", asker)`.

- [x] **Step 8:** Open and read `data/expense_claims.csv` using Python's `csv.DictReader`, which parses each row as a dictionary.

- [x] **Step 9:** Filter the rows where `row["employee_id"] == asker`, building a list of matching claims.

- [x] **Step 10:** Convert the `amount` field from string to int for each claim (the CSV reader returns strings).

- [x] **Step 11:** Sort the filtered claims by `expense_date` in descending order (newest first).

- [x] **Step 12:** Return the claims list as JSON using `json.dumps()` with `ensure_ascii=False`.

- [x] **Step 13:** Write the function's docstring for the AI model, describing what it returns, each field and its format, and that it takes no input.

- [x] **Step 14:** Run `uv run pytest tests/test_module3a.py` to verify all tests pass.

- [x] **Step 15:** Run `uv run tools_check.py --as E017` and verify it lists EXP-0033 only.

- [x] **Step 16:** Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 and EXP-0027 in that order.

- [x] **Step 17:** Run `uv run check.py` and verify every line passes.
