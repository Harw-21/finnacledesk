# Code Generation Plan - Module 2

## Step 1: Implement split_into_rules() in build_index.py
- [x] Read the existing build_index.py to understand context
- [x] Use RULE_ID_PATTERN.finditer() to find all rule headings with positions
- [x] Loop through matches to extract rule_id and title from regex groups
- [x] For each rule, slice text from end of heading to start of next heading
- [x] Handle the last rule (slice to end of document)
- [x] Strip whitespace from each rule's text
- [x] Build full_content as f"{rule_id} {title}\n\n{text}"
- [x] Return list of dicts with rule_id, title, text, full_content

## Step 2: Test split_into_rules() by building the index
- [x] Run `uv run build_index.py` and verify it ends with "Rules indexed: 12"
- [x] Check that no errors occur during handbook parsing

## Step 3: Implement search() in handbook_search.py
- [x] Read the existing handbook_search.py to understand context
- [x] Call embed_question(question) to get query vector
- [x] Call open_collection() to get ChromaDB collection
- [x] Query collection with collection.query(query_embeddings=[vector], n_results=TOP_K)
- [x] Extract ids, distances, metadatas from ChromaDB response
- [x] Build passage dicts with rule_id, title, text, source from metadata
- [x] Calculate score as max(0, min(1, 1 - distance)) for each passage
- [x] Return list of passage dicts (should already be sorted by ChromaDB)

## Step 4: Implement found_rule_ids() in handbook_search.py
- [x] Create a set of rule IDs from passages: {p["rule_id"] for p in passages}
- [x] Use RULE_ID.findall(reply) to extract all IDs mentioned in reply
- [x] Filter to keep only IDs that exist in the passages set
- [x] Deduplicate while preserving first-mention order using dict.fromkeys()
- [x] Return list of filtered rule IDs

## Step 5: Run the test suite
- [x] Run `uv run pytest tests/test_module2.py -v`
- [x] Verify all tests pass (live test skipped)
- [x] Fix any failures

## Step 6: Test through CLI with success criteria
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify response cites FIN-001
- [x] Verify citations list contains only rules the reply actually mentions
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify response shows no citation for FIN-099

## Step 7: Run full system check
- [x] Run `uv run check.py`
- [x] Verify all checks pass
- [x] Fix any failures

## Step 8: Test through chat API endpoint
- [x] Start the server with `uv run uvicorn main:app`
- [x] Send POST to 127.0.0.1:8000/api/chat with test question
- [x] Verify response includes citations with proper filtering
- [x] Stop the server
