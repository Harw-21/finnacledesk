# Code Generation Plan — Module 4: decide_claim()

## File: claim_rules.py

- [x] **Step 1:** Add helper function `_normalize_vendor(vendor: str) -> str` that strips whitespace, converts to uppercase, and collapses multiple spaces to one using a regex or split/join.

- [x] **Step 2:** In `decide_claim()`, build the duplicate detection set by iterating `earlier_claims` and creating a set of `(_normalize_vendor(claim["vendor"]), claim["expense_date"])` tuples.

- [x] **Step 3:** Parse the claim's expense date string to `datetime.date` using `date.fromisoformat(claim["expense_date"])`.

- [x] **Step 4:** Implement FIN-001 check - get `claim["grade"]` and look it up in `rules["meal_limit"]`. If the grade is not in the dict, set `passed = False`. Otherwise compare `claim["amount"] <= rules["meal_limit"][grade]`. Create check dict with rule_id "FIN-001", name "Meal limit for grade", checked string like "₹2,600 against limit ₹2,500 for grade 3" (or indicate no limit), and the passed boolean.

- [x] **Step 5:** Implement FIN-003 check - calculate age as `(today - expense_date).days`. Pass if `age <= rules["max_age_days"]`. Create check dict with rule_id "FIN-003", name "Expense within 30 days", checked string like "32 days old, deadline 30 days", and the passed boolean.

- [x] **Step 6:** Implement FIN-008 check - normalize the claim's vendor and check if `(normalized_vendor, claim["expense_date"])` is in the duplicate set. Create check dict with rule_id "FIN-008", name "Not a duplicate", checked string indicating if duplicate found or not, and the passed boolean (True if NOT in set).

- [x] **Step 7:** Create the checks list with the three check dicts in order: FIN-001, FIN-003, FIN-008.

- [x] **Step 8:** Implement decision logic - check if FIN-008 failed (not passed), return refused with FIN-008. Else check if FIN-003 failed, return refused with FIN-003. Else check if FIN-001 failed, return manager_review with empty decided_by. Else return approved with AUTO-001.

- [x] **Step 9:** Return the decision dict with keys "decision", "decided_by", and "checks".

- [x] **Step 10:** Run `uv run pytest tests/test_module4.py` and verify all 12 tests pass.

- [x] **Step 11:** Run `uv run pytest` to ensure earlier module tests still pass.

- [x] **Step 12:** Run `uv run check.py` to verify code style and linting.

- [x] **Step 13:** Test integration with `uv run ask.py --receipt receipts/RC-14.png --as E012` followed by `uv run ask.py "Yes, file it" --as E012` and verify approval with AUTO-001.
