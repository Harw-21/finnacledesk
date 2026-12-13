# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py` - Implement `split_into_rules()`
**What changes:** Fill the `split_into_rules(text)` function (currently raises NotImplementedError)

**Why:** This function parses the cleaned handbook text and extracts the 12 rules. Each rule starts with a heading matching `RULE_ID_PATTERN` (e.g., "### **FIN-001 Meals**"). The function uses regex to find all headings, then slices the text between consecutive headings to get each rule's content.

**Implementation approach:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings with their positions
- Extract rule_id (group 1) and title (group 2) from each match
- For each rule, slice text from end of its heading to start of next heading (or end of document)
- Strip whitespace from text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts in handbook order

### 2. `handbook_search.py` - Implement `search()`
**What changes:** Fill the `search(question)` function (currently raises NotImplementedError)

**Why:** This function performs semantic search over the handbook index. It converts the question to a vector using the given `embed_question()`, queries ChromaDB for the TOP_K (5) closest passages, and transforms the results into the format handler.py expects.

**Implementation approach:**
- Call `embed_question(question)` to get query vector
- Call `open_collection()` to get the ChromaDB collection
- Call `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- ChromaDB returns: ids, distances, metadatas, documents
- Build result list with rule_id, title, text, source from metadata, and score = max(0, min(1, 1 - distance))
- Return passages sorted by score descending (should already be sorted by ChromaDB)

### 3. `handbook_search.py` - Implement `found_rule_ids()`
**What changes:** Fill the `found_rule_ids(reply, passages)` function (currently raises NotImplementedError)

**Why:** This function filters out hallucinated rule IDs. Gemini sometimes cites rules that don't exist (like FIN-099) or weren't in the search results. Only IDs that appear in both the reply AND the passages should be shown as sources.

**Implementation approach:**
- Extract all rule IDs from passages into a set: `{p["rule_id"] for p in passages}`
- Use `RULE_ID.findall(reply)` to find all rule IDs mentioned in reply, in order
- Filter to keep only IDs that are in the passages set
- Deduplicate while preserving order (use dict.fromkeys() or manual tracking)
- Return list of rule IDs

## Tests to Write

No new test files needed. The module's locked test file `tests/test_module2.py` already covers:
- `test_the_handbook_splits_into_its_12_rules()` - verifies 12 rules with valid IDs
- `test_each_rule_has_its_id_title_and_text()` - checks FIN-001 structure and boundaries
- `test_the_closest_rule_comes_first()` - verifies search returns best match first
- `test_passages_are_best_first_with_all_their_fields()` - checks ordering, scores, fields
- `test_only_rule_ids_the_search_found_are_kept()` - tests found_rule_ids() directly
- `test_a_made_up_rule_is_never_shown_as_a_source()` - tests end-to-end through handler
- `test_live_the_meal_question_finds_fin_001()` - live test (skipped without RUN_LIVE=1)

## What We Will Not Do

- **Not changing locked files:** `tests/test_module2.py`, `handler.py`, `main.py`, `ui/` directory, the given helpers in `build_index.py` (download_handbook, clean_markdown, embed_passages, build_index), and the given helpers in `handbook_search.py` (open_collection, embed_question)

- **Not changing dependencies:** ChromaDB stays at version 1.5.9 as pinned in pyproject.toml

- **Not adding new features:** No additional search filters, no caching, no advanced ranking. The module scope is exactly three functions.

- **Not modifying handbook content:** We parse the handbook as-is from the saved file

- **Not adding conversation history:** Module 2 focuses on single-turn RAG; conversation context comes in Module 3

## Execution Order

1. Implement `split_into_rules()` in `build_index.py`
2. Run build_index.py to create the index with 12 rules
3. Implement `search()` in `handbook_search.py`
4. Implement `found_rule_ids()` in `handbook_search.py`
5. Run the test suite to verify all three functions work correctly
6. Test through CLI with the success criteria questions
7. Run check.py to verify full system health
