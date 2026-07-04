"""NL -> Cypher exact-match evaluation harness for the M11 Integration.

Methodology (NL -> Cypher exact-match -- post-normalization string equality):

Filter predictions to the question_ids in the gold fixture
(`data/kg_questions.json`). Normalize both predicted Cypher and gold Cypher
using `re.sub(r"\\s+", " ", s).strip()` (whitespace collapse + leading/trailing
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
"""

import json
import os
from typing import Tuple

import httpx

from lib.cypher_normalizer import normalize_cypher


API_URL = os.environ.get("API_URL", "http://localhost:8000")
FIXTURE_PATH = os.path.join(os.path.dirname(__file__), "data", "kg_questions.json")


def load_fixture():
    """Return the gold fixture as a list of {question_id, question, gold_cypher}."""
    with open(FIXTURE_PATH) as fh:
        return json.load(fh)


def run() -> Tuple[float, list]:
    """Run the harness end-to-end. Returns (exact_match_rate, per_question_results)."""
    #  implement per the methodology.
    # Steps:
    #   1. Load the fixture.
    fixture = load_fixture()
    
    matched_count = 0
    total_count = len(fixture)
    excluded_count = 0
    per_question_results = []
    #   2. For each question, POST /kg/query with {"question": q}.
    for item in fixture:
        q_id = item["question_id"]
        question = item["question"]
        gold_cypher = item["gold_cypher"]
            
        # Send the natural language question to the API
        response =httpx.post(f"{API_URL}/kg/query", json={"question": question}, timeout=30.0)
    #   3. If the response is 422 with UnsupportedQueryError, mark the question
    #      "excluded" -- do not count it in the denominator.
        if response.status_code == 422:
            excluded_count += 1
            per_question_results.append({
                "question_id": q_id,
                "question": question,
                "gold_cypher": gold_cypher,
                "predicted_cypher": "EXCLUDED (UnsupportedQueryError)",
                "status": "excluded",
                "exact_match": False
            })
            continue
                
        # Treat 5xx or unexpected failures as 0 (failed match) but include in denominator
        if response.status_code >= 500:
            per_question_results.append({
                "question_id": q_id,
                "question": question,
                "gold_cypher": gold_cypher,
                "predicted_cypher": f"ERROR_{response.status_code}",
                "status": "fail",
                "exact_match": False
            })
            continue
                
        response.raise_for_status()
        res_data = response.json()
        pred_cypher = res_data.get("cypher", "") 
    #   4. Otherwise, read the returned cypher field, normalize both predicted
    #      and gold via lib.cypher_normalizer.normalize_cypher, compare.
        norm_pred = normalize_cypher(pred_cypher)
        norm_gold = normalize_cypher(gold_cypher)
            
        # Binary string byte-equality comparison after normalization
        is_match = (norm_pred == norm_gold)
        if is_match:
            matched_count += 1
            status = "pass"
        else:
            status = "fail"
                
        per_question_results.append({
            "question_id": q_id,
            "question": question,
            "gold_cypher": gold_cypher,
            "predicted_cypher": pred_cypher,
            "status": status,
            "exact_match": is_match
        })
    #   5. Aggregate exact-match rate = matched / (total - excluded).
    denominator = total_count - excluded_count
    exact_match_rate = matched_count / denominator if denominator > 0 else 0.0
    
    return exact_match_rate, per_question_results
