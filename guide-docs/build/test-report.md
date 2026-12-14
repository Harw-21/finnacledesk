# Test Report: Module 5

## Module 5 tests
All 9 tests in `tests/test_module5.py` passed:

```
============================== 9 passed in 0.15s ==============================
```

The tests covered:
- HMAC-SHA256 signature computation and hex format
- Token creation with the correct form
- Token validation rejecting changed letters, wrong keys, bad forms, and expired links
- Decision recording with "first click wins" behavior

## All tests
All 59 tests passed, including the earlier modules:

```
59 passed in 31.60s
```

## Approval commands
The `approvals.py list` command showed two claims waiting for the manager (EXP-0035 and EXP-0037), each with Approve and Reject links.

The `approvals.py decide` command recorded the decision on the first call:

```
Decision recorded: approved
```

Running the same link again confirmed "first click wins":

```
Decision already recorded: approved. Nothing was changed.
```

## Code quality
All 9 checks in `check.py` passed:

```
Results: 9/9 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

This includes the check that `data/approval.key` is in `.gitignore`.

## Summary
The four functions in `links.py` are complete and working:
- `sign()` computes HMAC-SHA256 signatures
- `make_token()` builds signed tokens
- `check_token()` validates tokens, checking form, signature (with `hmac.compare_digest`), and expiry
- `record_decision()` uses a guarded UPDATE to enforce "first click wins"

Links cannot be forged or altered (any change breaks the HMAC-SHA256 signature), and only the first decision counts (the WHERE clause includes `status = 'manager_review'`).
