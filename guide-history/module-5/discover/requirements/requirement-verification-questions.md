# Requirement Verification Questions: Module 5

## Q1: Token format validation strictness
When checking a token's form in `check_token()`, what should happen if the claim ID format is wrong (not starting with "EXP-" or not followed by digits)?

A. Return `("invalid", "", "")` immediately  
B. Return `("invalid", claim_id, decision)` with the malformed values  
C. Raise an exception  
D. Other (please describe)

**Recommended:** A — The docstring says to return empty strings for claim_id and decision when the outcome is "invalid", so malformed tokens should follow that pattern.

[Answer]: A

## Q2: Expiry boundary condition
The docstring says "expired" means "now is at or after the expiry". Should the comparison be `now >= expires_at` or `now > expires_at`?

A. `now >= expires_at` (a link expires at the exact second shown)  
B. `now > expires_at` (a link works during the expiry second itself)  
C. Either works; the tests will tell us  
D. Other (please describe)

**Recommended:** A — "at or after" means greater-than-or-equal-to, so `now >= expires_at`.

[Answer]: A

## Q3: Signature encoding for the payload
When calling `hmac.new()`, the payload needs to be bytes. Should `sign()` encode the payload string as UTF-8?

A. Yes, encode as UTF-8  
B. Use ASCII  
C. Use the system default encoding  
D. Other (please describe)

**Recommended:** A — The docstring says "as UTF-8", so `payload.encode("utf-8")`.

[Answer]: A

## Q4: Handling whitespace in tokens
Should `check_token()` strip leading/trailing whitespace from the token before parsing it?

A. Yes, strip it (the user might copy-paste a link with extra spaces)  
B. No, treat any whitespace as making the token invalid  
C. Only strip newlines, not spaces  
D. Other (please describe)

**Recommended:** B — The token should be exact. If `approvals.py` calls `check_token()` with a stripped token (which it does via `token_from_link()`), we don't need to strip it again. Keep the function strict.

[Answer]: B

## Q5: What `record_decision()` returns when the row count is 0
If the UPDATE changes 0 rows (the claim wasn't waiting), should `record_decision()` return `False`?

A. Yes, return `False`  
B. Return `None`  
C. Raise an exception  
D. Other (please describe)

**Recommended:** A — The docstring says "Return True if this click was first", so if the row count is 0, this click was not first, and we return `False`.

[Answer]: A

## Q6: Error handling for database errors in `record_decision()`
If the UPDATE fails (for example, a foreign key violation or a constraint error), should `record_decision()` catch the exception or let it bubble up?

A. Let the exception bubble up to `approvals.py`  
B. Catch it and return `False`  
C. Catch it and log it, then return `False`  
D. Other (please describe)

**Recommended:** A — The docstring doesn't mention error handling, and `approvals.py` wraps the call in a transaction with its own error handling. Let the exception propagate so the transaction can roll back.

[Answer]: A

---

## Assumptions

1. The claim ID format is `EXP-` followed by digits (the tests use `EXP-0035`).
2. The decision is either `"approve"` or `"reject"` (no other values).
3. The expiry is an integer (seconds since 1970, UTC), and it fits in the range that can be converted to and from a string.
4. The signature is always 64 hexadecimal characters (the output of HMAC-SHA256 in hex).
5. `approvals.py` manages transactions, so `record_decision()` doesn't commit.
6. The secret key is always 32 bytes (the tests use 32 bytes, and `approvals.py` creates a 32-byte key).
