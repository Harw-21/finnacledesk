# Execution Plan — Module 4: decide_claim()

## Files to Change

### claim_rules.py
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of the three rules. This is the only file we change.

## Implementation Steps

### Step 1: Build the duplicate detection set
Create a set of `(normalized_vendor, expense_date)` tuples from `earlier_claims`. Normalize each vendor by stripping whitespace, converting to uppercase, and collapsing multiple spaces to one.

**Why first:** Building this once at the start makes every duplicate check O(1) instead of O(n), and it's needed before we can check FIN-008.

### Step 2: Parse the claim's expense date
Convert `claim["expense_date"]` from string "YYYY-MM-DD" to `datetime.date` for comparison. This is needed for both FIN-003 (deadline check) and FIN-008 (duplicate check).

**Why here:** We need the date as a date object, not a string, to calculate age correctly.

### Step 3: Implement FIN-001 (meal limit check)
Get the employee's grade from `claim["grade"]`. Look up the limit in `rules["meal_limit"]`. If the grade isn't in the dict, the check fails. Otherwise, compare `claim["amount"]` against the limit.

Create the check dict with rule_id "FIN-001", name "Meal limit for grade", a human-readable "checked" string showing the amount and limit, and "passed" True/False.

**Why this order:** The docstring lists rules in this order, and the tests expect checks in this order.

### Step 4: Implement FIN-003 (deadline check)
Calculate the age in days: `(today - expense_date).days`. Pass if ≤ 30, fail if > 30.

Create the check dict with rule_id "FIN-003", name "Expense within 30 days", a human-readable "checked" string showing the age and deadline, and "passed" True/False.

### Step 5: Implement FIN-008 (duplicate check)
Normalize the claim's vendor (strip, uppercase, collapse spaces). Check if `(normalized_vendor, expense_date)` is in the duplicate set built in Step 1.

Create the check dict with rule_id "FIN-008", name "Not a duplicate", a human-readable "checked" string, and "passed" True/False.

### Step 6: Determine the decision
Collect the three checks in a list. Apply the decision logic:
- If FIN-008 failed: return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`
- Else if FIN-003 failed: return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`
- Else if FIN-001 failed: return `{"decision": "manager_review", "decided_by": "", "checks": checks}`
- Else all passed: return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`

**Why this order:** Duplicates always refuse (guardrail G1), then deadline, then other issues go to manager review (guardrail G3).

## Tests to Run

1. `uv run pytest tests/test_module4.py` - must pass all 12 tests
2. `uv run pytest` - must pass all tests from earlier modules too
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` - must approve with AUTO-001
4. `uv run check.py` - must pass every line

## What We Will Not Do

- Change any other files (the given files already work)
- Change `tests/test_module4.py` (it's locked)
- Add defensive validation of inputs (we trust the caller)
- Add logging or debug output (pure function)
- Optimize beyond the O(1) duplicate check (not needed)
