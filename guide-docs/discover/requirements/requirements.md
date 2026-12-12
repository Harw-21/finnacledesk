# Module 2 Requirements: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance policy questions using the company handbook instead of Gemini's general knowledge. The desk searches the handbook for relevant rules, gives them to Gemini as context, and shows only real sources—never made-up rule IDs like FIN-099.

## Functional Requirements

### FR1: Split handbook into searchable passages
The `split_into_rules()` function parses the handbook and returns a list of rule dictionaries. Each rule has:
- `rule_id`: extracted from heading (e.g., "FIN-001")
- `title`: extracted from heading (e.g., "Meals")
- `text`: all content from end of heading to start of next rule heading, whitespace trimmed
- `full_content`: formatted as `"{rule_id} {title}\n\n{text}"` for embedding

The handbook contains 12 rules. Each rule's text must stop at the next rule heading (not swallow following rules).

**Test:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` verify 12 rules with correct structure, and that FIN-001's text doesn't contain "FIN-003".

### FR2: Search by semantic similarity
The `search()` function takes a question string and returns the TOP_K (5) most relevant handbook passages, ordered best-first. Each passage dict contains:
- `rule_id`, `title`, `text`, `source`: from the passage's Chroma metadata
- `score`: similarity score from 0 (unrelated) to 1 (identical meaning), calculated as `1 - cosine_distance`

The function uses the given `embed_question()` to vectorize the question and `open_collection()` to access the index, then queries Chroma with the vector. Scores are clamped to [0, 1] range.

**Test:** `test_the_closest_rule_comes_first()` verifies FIN-003 ranks first with score > 0.99 when the fake embedder points at it. `test_passages_are_best_first_with_all_their_fields()` checks descending order, score range, all required fields, and result count ≤ TOP_K.

### FR3: Filter out fabricated rule IDs
The `found_rule_ids()` function takes Gemini's reply text and the search passages, then returns a list of rule IDs that:
1. Appear in the reply (match pattern `[A-Z]+-\d{3}`)
2. Were actually found by the search (exist in passages list)
3. Are listed in the order the reply first mentions them
4. Are deduplicated (each ID appears once)

This is plain Python string parsing with the given `RULE_ID` regex—no AI call. A made-up ID like FIN-099 is never returned, so it never appears as a citation.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` verifies that reply mentioning "FIN-099 and FIN-001" with passages containing only FIN-001 and FIN-003 returns `["FIN-001"]`. `test_a_made_up_rule_is_never_shown_as_a_source()` confirms handler.py citations list excludes FIN-099 when it's not in the search results.

## Guardrails

**G1: No hallucinated sources** - `found_rule_ids()` acts as a filter: only IDs present in both the reply AND the search passages are returned. This prevents displaying made-up rules as authoritative sources.

**G2: Preserve rule boundaries** - `split_into_rules()` must stop each rule's text at the next rule heading. If rules overlap (one rule's text contains the next rule's content), Gemini receives incorrect context and may cite the wrong rule.

**G3: Maintain search quality** - Scores must stay in [0, 1] range and passages must be sorted best-first. Handler.py uses the top score to set confidence level ("verified" ≥ 0.7, "partial" < 0.7), so incorrect scoring breaks the UI's confidence display.

**G4: Respect locked files** - `tests/test_module2.py`, the given helpers in `build_index.py` (download, clean, embed, build_index), and `handler.py` must not change. The pinned ChromaDB version (1.5.9) must stay.

## How Requirements Are Tested

| Requirement | Test Method |
|-------------|-------------|
| FR1: 12 rules with structure | `test_the_handbook_splits_into_its_12_rules()` checks count and IDs; `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 has correct title, contains "2,500", doesn't contain "FIN-003" |
| FR2: Semantic search | `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` verify ordering, scores, and fields with fake embeddings |
| FR3: Filter fabricated IDs | `test_only_rule_ids_the_search_found_are_kept()` tests the function directly; `test_a_made_up_rule_is_never_shown_as_a_source()` tests end-to-end through handler |
| G1: No hallucinated sources | Same as FR3 |
| G2: Rule boundaries | `test_each_rule_has_its_id_title_and_text()` checks FIN-001 doesn't swallow FIN-003 |
| G3: Score range and order | `test_passages_are_best_first_with_all_their_fields()` asserts descending order and 0 ≤ score ≤ 1 |
| G4: Locked files | Manual review during code generation; test suite verifies handler.py behavior unchanged |

Additionally, success criteria include:
- `uv run build_index.py` ends with "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 only
- `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
- `uv run check.py` passes all checks
