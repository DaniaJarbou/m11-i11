## Headline

- NER Precision: 1.0000
- NER Recall: 1.0000
- NER F1: 1.0000
- KG Exact Match: 1.0000
- RAG Grounding Rate: 1.0000

## Methodologies

### NER Methodology
NER F1 evaluation harness for the M11 Integration.

Methodology (NER F1 -- token-level entity exact-match):

Filter the predictions to the document_ids present in the gold fixture
(`data/ner_conll30.json`); discard predictions for any other document_id. An
entity is a true positive (TP) iff a gold entity with the same `entity_text`
AND the same `entity_label` exists in the same `document_id` (string-equality
on `entity_text`; string-equality on `entity_label`; whitespace is not
normalized -- the M6 NER pipeline already returns trimmed entity text). An
entity in predictions with no matching gold entity is a false positive (FP).
A gold entity with no matching prediction is a false negative (FN). Compute
precision = TP / (TP + FP), recall = TP / (TP + FN), F1 = 2*P*R / (P + R).
Aggregate micro-averaged across documents -- sum TPs / FPs / FNs across all 30
documents, then compute. Threshold floor: F1 >= 0.65. NaN handling: if
TP + FP = 0, precision is 0; if TP + FN = 0, recall is 0; if both are 0, F1
is 0 (not NaN -- the report writes `0.0`, not `nan`).

This methodology paragraph appears verbatim in the integration spec, the
learner Integration Task page, and this docstring -- per the Evaluation
Methodology Rule.


### KG Methodology
NL -> Cypher exact-match evaluation harness for the M11 Integration.

Methodology (NL -> Cypher exact-match -- post-normalization string equality):

Filter predictions to the question_ids in the gold fixture
(`data/kg_questions.json`). Normalize both predicted Cypher and gold Cypher
using `re.sub(r"\s+", " ", s).strip()` (whitespace collapse + leading/trailing
strip), then uppercase the seven Cypher keywords MATCH, RETURN, WHERE,
OPTIONAL, WITH, LIMIT, ORDER BY in both strings using case-insensitive
substitution. Exact-match = the normalized predicted string equals the
normalized gold string. Aggregate as fraction of questions where exact-match
is True. Exclude from the denominator any question for which the `/kg/query`
endpoint returned HTTP 422 with `UnsupportedQueryError` (the W9B mapper's
documented "not supported by the bounded schema" response). Threshold floor:
exact-match >= 0.80. Tie-breaking: not applicable (the comparison is binary).

This methodology paragraph appears verbatim in the integration spec, the
learner Integration Task page, and this docstring -- per the Evaluation
Methodology Rule.


### RAG Methodology
RAG grounding-rate evaluation harness for the M11 Integration.

Methodology (RAG grounding rate -- citation-resolves-to-retrieved-chunk):

Filter to the question_ids in the gold fixture (`data/rag_questions.json`).
For each question: (i) call POST /rag/answer; (ii) read the candidate set
from the response's `retrieved` field (each entry carries a `chunk_id`).
A response is grounded iff (a) `response.citations` has length >= 1, AND
(b) every `chunk_id` in `response.citations` is in the candidate set for
the same question. Decline-exclusion: if
`response.answer` is exactly the canonical decline string (case-sensitive,
punctuation-sensitive, exact match against "I cannot answer this from the
available sources."), the question is excluded from the denominator (counted
as "declined", not "ungrounded"). Aggregate as grounding rate = grounded /
(total - declined). Threshold floor: grounding rate >= 0.85. Edge case: if
every question declines, the denominator is 0; the report writes `0.0 (all
declined)` rather than dividing by zero.

This methodology paragraph appears verbatim in the integration spec, the
learner Integration Task page, and this docstring -- per the Evaluation
Methodology Rule.


## Per-Endpoint Detail

### NER /extract

| Document ID | TP | FP | FN |
| --- | --- | --- | --- |
| doc-001 | 3 | 0 | 0 |
| doc-002 | 3 | 0 | 0 |
| doc-003 | 1 | 0 | 0 |
| doc-004 | 2 | 0 | 0 |
| doc-005 | 2 | 0 | 0 |
| doc-006 | 2 | 0 | 0 |
| doc-007 | 2 | 0 | 0 |
| doc-008 | 2 | 0 | 0 |
| doc-009 | 2 | 0 | 0 |
| doc-010 | 3 | 0 | 0 |
| doc-011 | 2 | 0 | 0 |
| doc-012 | 2 | 0 | 0 |
| doc-013 | 3 | 0 | 0 |
| doc-014 | 2 | 0 | 0 |
| doc-015 | 3 | 0 | 0 |
| doc-016 | 3 | 0 | 0 |
| doc-017 | 2 | 0 | 0 |
| doc-018 | 2 | 0 | 0 |
| doc-019 | 2 | 0 | 0 |
| doc-020 | 3 | 0 | 0 |
| doc-021 | 3 | 0 | 0 |
| doc-022 | 2 | 0 | 0 |
| doc-023 | 3 | 0 | 0 |
| doc-024 | 3 | 0 | 0 |
| doc-025 | 2 | 0 | 0 |
| doc-026 | 2 | 0 | 0 |
| doc-027 | 3 | 0 | 0 |
| doc-028 | 2 | 0 | 0 |
| doc-029 | 2 | 0 | 0 |
| doc-030 | 3 | 0 | 0 |

### KG /kg/query

| Question ID | Status | Exact Match |
| --- | --- | --- |
| kg-001 | pass | True |
| kg-002 | pass | True |
| kg-003 | pass | True |
| kg-004 | pass | True |
| kg-005 | pass | True |
| kg-006 | pass | True |
| kg-007 | pass | True |
| kg-008 | pass | True |
| kg-009 | pass | True |
| kg-010 | pass | True |
| kg-011 | pass | True |
| kg-012 | pass | True |
| kg-013 | pass | True |
| kg-014 | pass | True |
| kg-015 | pass | True |
| kg-016 | pass | True |
| kg-017 | pass | True |
| kg-018 | pass | True |
| kg-019 | pass | True |
| kg-020 | pass | True |
| kg-021 | pass | True |
| kg-022 | pass | True |
| kg-023 | pass | True |
| kg-024 | pass | True |
| kg-025 | excluded | False |

### RAG /rag/answer

| Question ID | Status | Grounded |
| --- | --- | --- |
| rag-001 | pass | True |
| rag-002 | pass | True |
| rag-003 | pass | True |
| rag-004 | pass | True |
| rag-005 | pass | True |
| rag-006 | pass | True |
| rag-007 | pass | True |
| rag-008 | pass | True |
| rag-009 | pass | True |
| rag-010 | pass | True |
| rag-011 | pass | True |
| rag-012 | pass | True |
| rag-013 | pass | True |
| rag-014 | pass | True |
| rag-015 | pass | True |
| rag-016 | pass | True |
| rag-017 | pass | True |
| rag-018 | pass | True |
| rag-019 | pass | True |
| rag-020 | pass | True |
## Derived /metrics Signals

| Endpoint | p95 Latency | Error Rate | Total Request Count |
| --- | --- | --- | --- |
| /extract | 0.0048 | 0.0000 | 622.0 |
| /kg/query | 0.0048 | 0.0457 | 503.0 |
| /rag/answer | 0.0047 | 0.0000 | 400.0 |
