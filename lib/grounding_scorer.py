"""RAG grounding-rate scoring functions -- testable in isolation.

Per the integration spec methodology paragraph (RAG grounding rate):

  - Decline detection. A response whose `answer` field equals the canonical
    decline string is excluded from the denominator.
  - Grounded detection. A non-decline response is grounded iff (a) at least
    one citation is present AND (b) every cited chunk_id is in the candidate
    set read from the response's `retrieved` field for the same question.

The split between this module and eval_rag.py exists so the scoring logic is
unit-testable.
"""
from typing import Iterable


DECLINE_STRING = "I cannot answer this from the available sources."


def is_decline(response: dict) -> bool:
    """Return True iff `response.answer` is exactly the canonical decline string.

    Case-sensitive, punctuation-sensitive, exact-match.
    """
    #  implement per the methodology.
    if not isinstance(response, dict):
        return False
        
    # Read the answer string from the response payload
    answer = response.get("answer")
    
    # Exact case-sensitive and punctuation-sensitive string equality check
    return answer == DECLINE_STRING


def is_grounded(response: dict, candidate_ids: Iterable[str]) -> bool:
    """Return True iff the response satisfies the two grounding conditions.

    (a) response.citations has length >= 1.
    (b) every chunk_id in response.citations is in candidate_ids.
    """
    #  implement per the methodology.
    if not isinstance(response, dict):
        return False
        
    citations = response.get("citations", [])
    
    # Condition (a): response.citations must have length >= 1
    if not citations or len(citations) < 1:
        return False
        
    # Convert candidate_ids iterable to a set for O(1) membership lookup efficiency
    candidates_set = set(candidate_ids)
    
    # Condition (b): every chunk_id in response.citations must be present in candidate_ids
    for citation in citations:
        if not isinstance(citation, dict):
            return False
            
        chunk_id = citation.get("chunk_id")
        
        # If any cited chunk_id is missing from the candidate set, grounding verification fails
        if chunk_id not in candidates_set:
            return False
            
    return True