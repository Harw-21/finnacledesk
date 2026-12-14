# Requirements: Module 5 — Signed links and "first click wins"

## Goal
Fill in four functions in `links.py` so that the manager can approve or reject claims using secure links that cannot be forged or altered, and where only the first decision counts, even if two clicks arrive at the same moment.

## Functional Requirements

### FR1: HMAC-SHA256 signature
`sign(payload, key)` computes the HMAC-SHA256 of the payload (encoded as UTF-8) using the given key, and returns it as 64 lowercase hexadecimal characters.

**Test:** `test_the_signature_is_hmac_sha256_in_hex()` checks that `sign()` produces the expected hex output for a known payload and key, that different payloads and keys produce different signatures, and that every character in the output is a hex digit.

### FR2: Token creation
`make_token(claim_id, decision, expires_at, key)` builds a token in the form `claim_id.decision.expires_at.signature`, where the signature is the output of `sign()` over the first three parts joined by dots.

**Test:** `test_a_good_link_works()` checks that `make_token()` produces a token with the correct form (three dots, starts with the claim ID), and that `check_token()` accepts it.

### FR3: Token validation
`check_token(token, key, now)` parses the token and returns `(outcome, claim_id, decision)`:
- `outcome` is `"invalid"` if the token has the wrong form (claim ID not matching `EXP-\d+`, decision not `approve` or `reject`, expiry not digits, signature not 64 hex characters) or if the signature doesn't match. For `"invalid"`, `claim_id` and `decision` are empty strings.
- `outcome` is `"expired"` if `now >= expires_at` (the link has reached or passed its expiry).
- `outcome` is `"ok"` if the token is well-formed, the signature matches, and the link has not expired.

Signatures are compared with `hmac.compare_digest()`, never `==`, so the time taken doesn't reveal how many characters of a forged signature matched.

**Test:** `test_a_changed_letter_is_refused()`, `test_a_link_signed_with_another_key_is_refused()`, `test_a_badly_formed_token_is_refused()`, and `test_an_expired_link_is_refused()` check that any altered or malformed token is rejected, and that expiry is enforced at the exact second.

### FR4: Race-safe decision recording
`record_decision(conn, claim_id, new_status)` records the manager's decision by running one UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The row count tells whether this click was first. If the row count is 1, the function returns `True`. If it is 0 (the claim was not waiting, or someone else already decided), the function returns `False` and changes nothing. The function does not commit; `approvals.py` manages the transaction.

**Test:** `test_the_first_click_records_the_decision()` checks that the first call returns `True` and updates the claim. `test_a_second_click_changes_nothing()` checks that a second call returns `False` and leaves the status unchanged. `test_a_claim_that_is_not_waiting_is_never_changed()` checks that a claim with a different status is not touched.

## Guardrails

### GR1: Links cannot be forged or altered
Each link carries an HMAC-SHA256 signature made with a secret key that only the desk holds. Changing any part of the token (claim ID, decision, expiry, or a single character in the signature) makes `check_token()` return `"invalid"`. HMAC-SHA256 is a keyed hash: without the key, an attacker cannot produce a valid signature for a modified token.

**Enforcement:** `check_token()` recomputes the signature for the payload `claim_id.decision.expires_at` using the key, then compares it with the token's signature using `hmac.compare_digest()`. If they don't match, the token is invalid.

### GR2: Only the first decision counts
If the manager clicks Approve twice, or Approve and then Reject, the second click records nothing, even if both requests arrive at the same moment. This is enforced by a guarded UPDATE: the WHERE clause includes `status = 'manager_review'`, so the update only succeeds if the claim is still waiting. If two clicks race, only one can change the row; the other sees a row count of 0 and returns `False`.

**Enforcement:** `record_decision()` uses `UPDATE ... WHERE claim_id = ? AND status = 'manager_review'`. The database serializes the two updates: one changes the status to `approved` or `rejected`, and the other sees that the status is no longer `manager_review`, so its WHERE clause matches zero rows and it changes nothing.

### GR3: Keys stay secret
The key in `data/approval.key` is never printed, logged, or committed. It is read only inside `approvals.py`, and `links.py` receives it as a parameter, never reads the file itself. `data/approval.key` is already in `.gitignore`.

**Enforcement:** No code in `links.py` or `approvals.py` prints or logs the key. The commit checklist includes a grep that searches staged files for key patterns and fails if it finds any.
