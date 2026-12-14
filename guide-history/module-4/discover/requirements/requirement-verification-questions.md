# Requirements Verification Questions — Module 4

## Question 1: Edge case behavior for the meal limit check (FIN-001)
When an employee's grade has no entry in the rule card (for example an empty grade string, or a grade like "4" that isn't listed), should the function:

A. Return "manager_review" with FIN-001 marked as not passed (**Recommended**)
B. Return "refused" with decided_by "FIN-001"
C. Skip the FIN-001 check and proceed to the other rules
D. Other (please describe)

**Reason:** The docstring says "anything not clearly fine goes to manager_review", and a missing grade limit is not clearly fine. The tests confirm this with `test_no_known_limit_for_the_grade_goes_to_the_manager`.

**[Answer]:** A

---

## Question 2: Order of refusal priority
If a claim fails both FIN-003 (deadline) and FIN-008 (duplicate), which rule should decide_by report?

A. FIN-008 always wins (**Recommended**)
B. FIN-003 always wins
C. The first rule checked in order
D. Other (please describe)

**Reason:** The test `test_a_duplicate_wins_over_the_deadline` explicitly checks this scenario and expects FIN-008 to be the deciding rule. This makes sense because a duplicate is a more fundamental problem - the claim has already been submitted.

**[Answer]:**  A

---

## Question 3: Date comparison for FIN-003
The docstring says "30 days passes, 31 fails". Should this be:

A. Inclusive of the 30th day (today - 30 days is exactly the cutoff) (**Recommended**)
B. Exclusive of the 30th day (must be strictly less than 30 days old)
C. Other (please describe)

**Reason:** The test `test_thirty_days_old_passes` with expense_date "2026-11-09" and TODAY "2026-12-09" (exactly 30 days) expects approval, so it's inclusive.

**[Answer]:**  A

---

## Question 4: Vendor normalization for FIN-008
When comparing vendor names for duplicates, should the normalization:

A. Convert to uppercase and collapse multiple spaces to one (**Recommended**)
B. Only collapse spaces, keep original case
C. Remove all whitespace entirely
D. Other (please describe)

**Reason:** The test `test_a_duplicate_is_refused_by_fin_008` shows "CAFE AROMA" in earlier_claims matching "Cafe  Aroma " (with extra spaces and different case) in the new claim. Converting both to uppercase and collapsing spaces is the simplest way to make this work.

**[Answer]:**  A

---

## Question 5: What should the "checked" field contain in each check result?
Each check dictionary must include a "checked" field showing what was compared. Should this be:

A. A human-readable string like "₹2,600 against limit ₹2,500 for grade 3" (**Recommended**)
B. A structured dictionary with the actual values
C. Just the values being compared, like "2600 vs 2500"
D. Other (please describe)

**Reason:** The test `test_each_check_says_what_was_compared` asserts that `check["checked"]` exists and is truthy. Looking at `claim_decision.py`, the checks there use descriptive strings like "category read from the receipt: meal". A human-readable explanation helps when reviewing why a decision was made.

**[Answer]:**  A

---

## Question 6: Should the function validate the shape of its inputs?
If the claim is missing a required field (like "grade" or "amount"), or if rules is malformed, should decide_claim:

A. Assume inputs are always valid and proceed (may raise an error if something is missing) (**Recommended**)
B. Return "manager_review" with an error message
C. Raise a ValueError with a descriptive message
D. Other (please describe)

**Reason:** The docstring says this is "plain Python" with no files or database, and the function signature shows typed parameters. The tests all pass valid inputs. Since `claim_decision.py` gathers and shapes the data before calling us, we can trust the inputs. Letting Python's natural KeyError or TypeError surface is simpler than defensive checks.

**[Answer]:** A

---

## Assumptions

1. **Date format:** The expense_date in the claim dict is a string in "YYYY-MM-DD" format, which needs to be parsed to datetime.date for comparison.

2. **Amount type:** The amount in the claim dict is already a number (int or float), not a string.

3. **Earlier claims format:** Each dict in earlier_claims has at least "vendor" (string) and "expense_date" (string in "YYYY-MM-DD" format).

4. **Check order:** The checks list should contain the three rules in the order they appear in the docstring: FIN-001, FIN-003, FIN-008.

5. **Empty earlier_claims:** An empty list means no earlier claims, so FIN-008 always passes.

6. **Whitespace:** Leading and trailing spaces on vendor names should be stripped before normalization (e.g., "Cafe  Aroma " becomes "CAFE AROMA" after strip, uppercase, and space collapse).
