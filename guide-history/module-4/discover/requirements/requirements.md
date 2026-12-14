# Requirements — Module 4: decide_claim()

## Goal

Implement `decide_claim()` in `claim_rules.py` to enforce three financial rules in plain Python. The function decides whether an expense claim is approved, refused, or needs manager review. It must be pure (no AI, files, database, or clock) so it cannot be fooled and is easy to test.

## Functional Requirements

### FR1: Check meal limit by employee grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. Grade 1 = ₹1,500, grade 2 = ₹2,000, grade 3 = ₹2,500. If the grade has no limit in the rules (empty string or unknown grade), the check fails and the claim goes to manager review.

**Test:** Compare `claim["amount"]` against `rules["meal_limit"][claim["grade"]]`. Pass if amount ≤ limit.

### FR2: Enforce 30-day deadline (FIN-003)
The expense date must be at most 30 days old (inclusive). An expense exactly 30 days old passes; 31 days old is refused.

**Test:** Parse `claim["expense_date"]` to `datetime.date`, compute `(today - expense_date).days`, and pass if ≤ 30.

### FR3: Detect duplicate claims (FIN-008)
Refuse if an earlier claim has the same vendor and date. Vendor comparison ignores case and extra spaces: "Cafe  Aroma " matches "CAFE AROMA". Build a set of normalized `(vendor, date)` pairs once from `earlier_claims` for fast lookup.

**Test:** Normalize the claim's vendor (strip, uppercase, collapse multiple spaces to one), then check if `(normalized_vendor, expense_date)` is in the set.

### FR4: Return structured decision with checks
Return `{"decision": str, "decided_by": str, "checks": list[dict]}`. Each check dict has `rule_id`, `name`, `checked` (what was compared, human-readable), and `passed` (bool).

**Test:** Assert the shape and content of the returned dict match the expected structure in all test cases.

### FR5: Decision logic
- If FIN-008 fails (duplicate), return `{"decision": "refused", "decided_by": "FIN-008"}`.
- Else if FIN-003 fails (deadline), return `{"decision": "refused", "decided_by": "FIN-003"}`.
- Else if FIN-001 fails or any other issue, return `{"decision": "manager_review", "decided_by": ""}`.
- Else all three pass, return `{"decision": "approved", "decided_by": "AUTO-001"}`.

**Test:** Run all 12 tests in `test_module4.py` and verify each decision and decided_by value.

## Guardrails

### G1: Duplicates always refuse, never review
A duplicate is refused immediately (FIN-008), even if the deadline also failed. This prevents resubmitting the same claim hoping for a different answer.

**Enforcement:** Check FIN-008 and return "refused" before considering other outcomes. Test: `test_a_duplicate_wins_over_the_deadline`.

### G2: Unknown grades go to manager, never approval
If the employee's grade is not in `rules["meal_limit"]`, the claim goes to "manager_review", never "approved". We don't guess or use a default limit.

**Enforcement:** Check if `claim["grade"]` is a key in `rules["meal_limit"]` before comparing the amount. Test: `test_no_known_limit_for_the_grade_goes_to_the_manager`.

### G3: Anything not clearly fine goes to manager review
Any edge case or unclear situation results in "manager_review" with `decided_by` empty, never "approved". Only claims that pass all three rules cleanly are approved.

**Enforcement:** The decision logic defaults to "manager_review" unless all checks explicitly pass. Test: all manager_review test cases.

### G4: Pure function with no side effects
No AI calls, no file reads, no database queries, no system clock access. All data arrives as arguments. This makes the function easy to test and impossible to manipulate with prompt injection or malicious receipt text.

**Enforcement:** Use only the four parameters; call no external functions except standard library date parsing. Test: all tests run with no network, files, or database.

## How Requirements Are Tested

1. **FIN-001 meal limit:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

2. **FIN-003 deadline:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

3. **FIN-008 duplicates:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`, `test_a_duplicate_wins_over_the_deadline`

4. **Decision structure:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_each_check_says_what_was_compared`

5. **Integration:** Run the full flow with `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` and verify "Approved automatically (AUTO-001)".

6. **Code quality:** `uv run check.py` passes all linting and formatting checks.
