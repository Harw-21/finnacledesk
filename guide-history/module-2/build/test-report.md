# Test Report - Module 2
**Date:** 2026-12-12T16:34:33Z

## Implementation Summary

Implemented three functions for RAG (Retrieval-Augmented Generation) over the Finance handbook:

1. **split_into_rules()** in build_index.py - Parses the handbook into 12 searchable rule passages
2. **search()** in handbook_search.py - Finds the 5 most semantically similar passages using vector embeddings
3. **found_rule_ids()** in handbook_search.py - Filters out hallucinated rule IDs from Gemini's replies

## Test Results

### 1. Unit Tests (pytest)
```
uv run pytest tests/test_module2.py -v
```

**Result:** ✓ PASS
```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Harsh\Documents\langAI\workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collected 7 items                                                              
tests\test_module2.py ......s                                            [100%]
======================== 6 passed, 1 skipped in 1.15s =========================
```

All 6 tests passed. The 7th test (live test) was skipped as expected (requires RUN_LIVE=1).

### 2. Index Building
```
uv run build_index.py
```

**Result:** ✓ PASS
```
2026-12-12 16:30:49,773 - __main__ - INFO - ✓ Index building complete!
2026-12-12 16:30:49,773 - __main__ - INFO -   - Handbook: handbook\finance-policy.md
2026-12-12 16:30:49,773 - __main__ - INFO -   - Index: chroma_data/
2026-12-12 16:30:49,773 - __main__ - INFO -   - Rules indexed: 12
```

The handbook was successfully split into 12 rules and indexed in ChromaDB.

### 3. CLI Test: Real Question
```
uv run ask.py "What is my meal limit?" --as E012
```

**Result:** ✓ PASS

The response correctly cited FIN-001:
```json
{
  "reply": "Your meal limit depends on your grade...",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Key observation:** The reply mentioned HR-017, but it was correctly NOT included in citations because HR-017 wasn't in the search results. This demonstrates proper filtering.

### 4. CLI Test: Made-up Rule
```
uv run ask.py "What does rule FIN-099 say?" --as E012
```

**Result:** ✓ PASS

The response correctly showed NO citation for FIN-099:
```json
{
  "reply": "The provided handbook passages do not contain any information about rule FIN-099...",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

No "citations" field present - FIN-099 was correctly filtered out as a hallucination.

### 5. System Health Check
```
uv run check.py
```

**Result:** ✓ PASS
```
Results: 8/8 checks passed

✓ All checks passed! FinnacleDesk is ready to use.
```

All system checks passed:
- Environment Settings
- Chat Page (GET /)
- Employees Endpoint (GET /api/employees)
- Chat Endpoint (POST /api/chat)
- Gemini API
- LangSmith Tracing
- Handler Function
- Handbook Index (Module 2)

### 6. API Endpoint Test
```
POST http://127.0.0.1:8000/api/chat
```

**Result:** ✓ PASS

The API correctly returned citations with FIN-001, and properly filtered out HR-017 that was mentioned in the reply but not found in search results.

## How RAG Works (Explanation)

This module implements a simple but effective RAG pipeline:

1. **Indexing (build_index.py):**
   - The handbook is split into 12 passages, one per rule
   - Each passage is converted to a 768-dimensional vector using Gemini embeddings
   - Vectors are stored in ChromaDB with cosine similarity metric

2. **Retrieval (handbook_search.py):**
   - User's question is converted to the same vector space
   - ChromaDB finds the 5 closest passages by cosine similarity
   - Score = 1 - cosine_distance, so identical meaning scores 1.0, unrelated scores 0.0

3. **Augmentation (handler.py):**
   - The 5 closest passages are given to Gemini as context
   - Gemini generates a reply based ONLY on these passages

4. **Source Verification (found_rule_ids):**
   - Gemini sometimes cites rules not in the passages (hallucination)
   - We filter citations to show only rules that BOTH:
     - Appear in Gemini's reply, AND
     - Were actually found by the search
   - This prevents showing made-up sources like FIN-099

## Success Criteria Verification

| Criterion | Status | Evidence |
|-----------|--------|----------|
| pytest passes | ✓ PASS | "6 passed, 1 skipped in 1.15s" |
| build_index.py ends with "Rules indexed: 12" | ✓ PASS | "Rules indexed: 12" in output |
| "What is my meal limit?" cites FIN-001 | ✓ PASS | citations[0].id = "FIN-001" |
| Citations list only rules reply names | ✓ PASS | HR-017 mentioned but not cited (not in search) |
| "What does rule FIN-099 say?" shows no FIN-099 citation | ✓ PASS | No citations field in response |
| check.py passes every line | ✓ PASS | "8/8 checks passed" |

**All success criteria met.**
