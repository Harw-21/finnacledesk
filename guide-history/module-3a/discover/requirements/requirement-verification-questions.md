# Requirements Verification Questions: Module 3a

These questions clarify what the `get_my_expense_claims` tool must do and how it enforces the security rule.

## 1. What happens when an employee has no claims?

An employee might exist in `employees.csv` but have no rows in `expense_claims.csv`.

A. Return an empty JSON list `[]` (recommended)
B. Return `null`
C. Return an error message
D. Other (please describe)

**Why A is recommended:** An empty list is a valid result: "you asked, there are none." It makes the caller's code simpler (always iterate the list) and is consistent with how search results work.

[Answer]: A. Return an empty JSON list

---

## 2. What about an employee ID that is not in `employees.csv` at all, such as E999?

A. Return an empty list, same as an employee with no claims (recommended)
B. Return an error "Unknown employee"
C. Other (please describe)

**Why A is recommended:** The tool returns claims for the asker. If the asker has none, the answer is an empty list. The tool does not need to validate employee existence: that is the authentication layer's job (which passes the asker_id).

[Answer]:A & B

---

## 3. The CSV has these fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. Should the tool return all of them?

A. Return all fields as they are (recommended)
B. Return only some fields (which ones?)
C. Rename or transform some fields (how?)
D. Other (please describe)

**Why A is recommended:** The model and the employee need the full picture to answer questions. `decided_by` and `submitted_on` are part of the claim's history. Filtering fields here makes future questions harder.

[Answer]: A

---

## 4. The CSV's `amount` field is a number. How should it appear in the JSON?

A. As a JSON number, for example `4200` (recommended)
B. As a string with currency, for example "₹4200"
C. As a string without currency, for example "4200"
D. Other (please describe)

**Why A is recommended:** Numbers in JSON are easier for the model to compare and for code to process. The tool's description will state "amounts in rupees," so the model knows the unit.

[Answer]: A

---

## 5. If the CSV file is missing or unreadable, what should the tool do?

A. Raise an exception so the desk sees the tool call failed
B. Return an empty list
C. Return an error message as JSON
D. Other (please describe)

**Why A is recommended:** A missing CSV is a configuration or deployment error, not a "no claims found" case. An exception tells the system something is wrong, so it can be fixed.

[Answer]: A

---

## 6. Should the tool log every call, or only errors?

A. Log every call with the asker's ID (recommended)
B. Log only errors (missing asker, file not found, etc.)
C. Log nothing
D. Other (please describe)

**Why A is recommended:** Following the existing pattern (`search_handbook` logs "called by %s"). Each tool call is worth one log line for debugging and audit: who asked, and when.

[Answer]: A

---

## Assumptions

I am assuming:

1. **The CSV files are in the project's `data/` folder**, relative to where the MCP server runs. The server's `cwd` is set to `PROJECT_FOLDER` in `mcp_runtime.py`, so `Path("data/expense_claims.csv")` will find it.

2. **The CSV is well-formed**, with the header row and each data row having exactly 9 fields in the order shown in the test file. If a row is malformed, the tool will fail (and that is acceptable for this module).

3. **Dates in the CSV are already YYYY-MM-DD**, so the tool returns them as strings without parsing or reformatting.

4. **The `status` and `decided_by` fields are strings** (they might be empty for pending claims, as shown by EXP-0033 in the CSV).

5. **The tool will read the CSV on every call.** For this module, there is no caching. Six claims is small enough that reading the file each time is fast and simple.

If any of these assumptions is wrong, please let me know.
