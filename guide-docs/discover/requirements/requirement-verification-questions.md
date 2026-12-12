# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When extracting each rule's text, should we:
- **A. Include only the paragraph after the heading** (stop at first blank line)
- **B. Include all content until the next rule heading** (recommended)
- **C. Include content until any heading (including non-rule headings)**
- D. Other (please describe)

**Recommendation:** B - The docstring says "from the end of its heading to the start of the next heading", and the test checks that FIN-001 doesn't contain "FIN-003", so each rule should capture all its content including bullet lists and multiple paragraphs.

[Answer]: B

---

## Question 2: Score calculation edge cases
If Chroma returns a cosine distance greater than 1 or negative (which shouldn't happen but could due to floating point):
- **A. Clamp the final score to [0, 1]** (recommended)
- B. Raise an error
- C. Return the raw value
- D. Other (please describe)

**Recommendation:** A - The requirement says "score from 0 to 1" and "kept between 0 and 1", so we should clamp any edge cases.

[Answer]: A

---

## Question 3: Rule ID matching in found_rule_ids()
Should we match rule IDs case-sensitively?
- **A. Yes, exact match only (FIN-001 matches FIN-001)** (recommended)
- B. No, case-insensitive (FIN-001 matches fin-001)
- C. Other (please describe)

**Recommendation:** A - The pattern is `[A-Z]+-\d{3}` (capital letters only), and the handbook uses capitals consistently.

[Answer]: A

---

## Question 4: Duplicate rule IDs in reply
If the reply mentions the same rule ID multiple times (e.g., "FIN-001 says X. Also see FIN-001."):
- **A. Include it once, at first mention** (recommended)
- B. Include it multiple times
- C. Other (please describe)

**Recommendation:** A - The docstring says "in the order the reply first names them", which implies deduplication.

[Answer]: A

---

## Question 5: Empty or whitespace-only text
If a rule's text section is empty or only whitespace:
- A. Skip the rule entirely
- **B. Keep it with empty text field** (recommended)
- C. Raise an error
- D. Other (please describe)

**Recommendation:** B - The handbook has 12 rules, and all tests expect 12 rules. We should preserve structure even if text is empty (though the real handbook shouldn't have empty rules).

[Answer]: B

---

## Question 6: Number of search results
Should search() return exactly TOP_K results or up to TOP_K?
- A. Exactly TOP_K (pad if fewer available)
- **B. Up to TOP_K (fewer if collection is smaller)** (recommended)
- C. Other (please describe)

**Recommendation:** B - The test says "len(passages) <= handbook_search.TOP_K", implying it's a maximum, not exact count.

[Answer]: B

---

## Assumptions

1. **Handbook structure:** The handbook follows the pattern shown in the saved file, with rules starting with `### **[A-Z]+-\d{3} Title**` headings.

2. **ChromaDB behavior:** The collection's `query()` method returns results with a 'distances' field containing cosine distances.

3. **Text encoding:** All text is UTF-8 encoded (Python default for string operations).

4. **Gemini embeddings:** The embedding dimension and format are handled by the given `embed_question()` function.

5. **Testing:** The fake embedder in tests returns normalized vectors, so cosine distances will be in [0, 2] range (1 - cos, where cos is in [-1, 1]).

6. **Performance:** With only 12 rules, we don't need optimization for large collections.
