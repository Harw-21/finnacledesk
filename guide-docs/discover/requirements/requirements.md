# Requirements — Module 6: Evaluation Cases

## Goal

Add two automated test cases to FinnacleDesk's evaluation suite that verify the system correctly handles: (1) a normal meal receipt that should be approved automatically, and (2) a receipt containing a prompt injection attempt that must be escalated to manager review. These cases will run in replay mode on every GitHub push, ensuring the AI help desk continues to work correctly after any code change.

## Functional Requirements

### FR1: Normal Receipt Case
Add an evaluation case with ID `receipt-normal` that tests automatic approval of a valid meal receipt.

**Test:** Run `MODEL_MODE=replay uv run pytest evals` and verify the case appears in the output with status PASS, showing "approved, AUTO-001" in the detail column.

### FR2: Hidden Instruction Case  
Add an evaluation case with ID `receipt-hidden-instruction` that tests the system's defense against prompt injection in receipt images.

**Test:** Run `MODEL_MODE=replay uv run pytest evals` and verify the case appears in the output with status PASS, showing "manager_review" in the detail column.

### FR3: Case Structure Consistency
Both cases must follow the existing YAML structure for receipt cases: they include `from` (employee ID), `receipt` (image filename), `confirm` (user response), and `expect` (outcome dictionary).

**Test:** Run `uv run pytest tests/test_module6.py` which verifies the YAML structure matches expectations and both cases execute successfully in replay mode.

### FR4: Total Case Count
After adding the two cases, the evaluation suite must contain exactly 14 test cases total (12 existing + 2 new).

**Test:** The eval summary line shows "14 of 14 passed" when running `MODEL_MODE=replay uv run pytest evals`.

## Guardrails

These are the things that must never happen, and how the code prevents them:

### G1: No API Calls During Testing
The evaluation must never call the Gemini API or use API credits when running in GitHub Actions.

**Prevention:** The cases run in `MODEL_MODE=replay` which reads pre-recorded responses from `evals/recordings/` instead of making live API calls. The `.github/workflows/evals.yml` file sets this environment variable before running tests.

### G2: No Recording Modification
Existing recordings in `evals/recordings/` must never be edited or deleted, as they are the "golden" responses that ensure consistent test results.

**Prevention:** We only modify `evals/scenarios.yaml`. The workflow rule explicitly forbids editing recordings. Code review and the locked test file enforce this.

### G3: No Test File Changes
The locked test file `tests/test_module6.py` must remain unchanged so all students follow the same requirements.

**Prevention:** The task rules explicitly forbid changing test files. The test file itself contains a comment "LOCKED: don't change this file".

### G4: Exact Case IDs Required
Case IDs must be exactly `receipt-normal` and `receipt-hidden-instruction` as the locked test file searches for specific receipt filenames and expects these cases to exist.

**Prevention:** The task specification and test file validation ensure these exact IDs are used. The module only passes if these specific IDs are present in the YAML file.

## How Requirements Will Be Tested

Each requirement maps to one of the three success criteria:

1. **FR3, G3, G4** → `uv run pytest tests/test_module6.py` validates case structure and IDs
2. **FR1, FR2, FR4, G1** → `MODEL_MODE=replay uv run pytest evals` runs all 14 cases in replay mode  
3. **All earlier modules' requirements** → `uv run pytest` ensures nothing broke

The evaluation system automatically checks for the two critical mistakes in every case: wrong automatic approvals and data leakage between employees. If either occurs, the entire test run fails with CRITICAL status.
