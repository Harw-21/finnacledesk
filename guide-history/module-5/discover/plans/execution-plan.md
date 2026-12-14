# Execution Plan: Module 5

## Files to change

### 1. `links.py`
Fill in the four functions:
- `sign()`: compute HMAC-SHA256 and return as hex
- `make_token()`: build the token string
- `check_token()`: parse and validate the token
- `record_decision()`: execute the guarded UPDATE

This is the only file that will change.

## Tests to write

No new test files. The locked tests in `tests/test_module5.py` already cover all four functions:
- Signature computation and hex format
- Token creation and form
- Token validation (changed letters, wrong key, bad form, expiry)
- Decision recording (first click, second click, non-waiting claim)

## Tests to run

1. `uv run pytest tests/test_module5.py` — the new tests
2. `uv run pytest` — all tests, including earlier modules
3. `uv run approvals.py list` — see a waiting claim with links
4. `uv run approvals.py decide "<approve link>"` — record a decision
5. `uv run check.py` — lint and format check

## What I will not do

- I will not change `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (they are given and locked).
- I will not add new features beyond the four functions (no logging, no extra validation, no UI changes).
- I will not change how the key is stored or managed (that is `approvals.py`'s responsibility).
- I will not add transaction or commit logic to `record_decision()` (`approvals.py` owns the transaction).
