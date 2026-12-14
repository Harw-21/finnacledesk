# Code Generation Plan: Module 5

## Step 1: Implement `sign()`
- [x] Import `hmac` and `hashlib` at the top of `links.py`
- [x] Encode the payload as UTF-8
- [x] Create an HMAC object with SHA256, the key, and the encoded payload
- [x] Return the hexdigest (64 lowercase hex characters)

## Step 2: Implement `make_token()`
- [x] Build the payload string as `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign()` with the payload and key
- [x] Return the full token as `f"{payload}.{signature}"`

## Step 3: Implement `check_token()`
- [x] Parse the token by splitting on dots; expect exactly 4 parts
- [x] Extract `claim_id`, `decision`, `expires_at_str`, and `signature`
- [x] Validate the form:
  - Claim ID matches the pattern `EXP-\d+` (starts with "EXP-" followed by digits)
  - Decision is either "approve" or "reject"
  - Expiry string is all digits
  - Signature is exactly 64 hexadecimal characters (all in `0-9a-f`)
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Convert `expires_at_str` to an integer
- [x] Check expiry: if `now >= expires_at`, return `("expired", claim_id, decision)`
- [x] Recompute the signature by calling `sign()` on the first three parts joined by dots
- [x] Compare signatures using `hmac.compare_digest()`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] If everything checks out, return `("ok", claim_id, decision)`

## Step 4: Implement `record_decision()`
- [x] Execute the UPDATE statement: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?`
- [x] Parameters: `(new_status, "manager", claim_id, "manager_review")`
- [x] Get the row count from the cursor
- [x] Return `True` if row count is 1, `False` otherwise
- [x] Do not commit

## Step 5: Run the tests
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [x] Run `uv run pytest` to ensure earlier tests still pass
- [x] Run `uv run approvals.py list` to see a waiting claim (file RC-10 if needed)
- [x] Run `uv run approvals.py decide "<approve link>"` twice to test "first click wins"
- [x] Run `uv run check.py` to verify code quality

## Step 6: Write the test report
- [x] Quote the actual test output showing all tests passed
- [x] Quote the approvals.py commands showing the decision was recorded once
- [x] Quote check.py output showing all lines passed
