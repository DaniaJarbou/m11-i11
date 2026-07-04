"""Cypher normalization for the NL -> Cypher exact-match harness.

Per the integration spec methodology paragraph (NL -> Cypher exact-match):
collapse whitespace, strip leading/trailing whitespace, then case-insensitively
uppercase the seven Cypher keywords (MATCH, RETURN, WHERE, OPTIONAL, WITH,
LIMIT, ORDER BY). After normalization, two strings are exact-match iff they
are byte-equal.

The split between this module and eval_kg.py exists so the normalization logic
is unit-testable without a live backend.
"""

import re

KEYWORDS = (
    "MATCH",
    "RETURN",
    "WHERE",
    "OPTIONAL",
    "WITH",
    "LIMIT",
    "ORDER BY",
)


def normalize_cypher(s: str) -> str:
    """Return `s` normalized per the integration spec methodology: whitespace
    collapse and keyword uppercasing. See the module docstring for the full
    methodology paragraph.
    """
    #  implement per the methodology. The keyword list is closed (the W9B
    # mapper's vocabulary).
    if not s:
        return ""

    # Step 1: Collapse all runs of consecutive whitespace characters into a single space, and trim ends
    normalized = " ".join(s.split())
    
    # Step 2: Case-insensitively find and uppercase the specific seven Cypher keywords
    # We use regex with word boundaries (\b) to ensure we don't accidentally modify parts of identifier names.
    for keyword in KEYWORDS:
        # Create a case-insensitive regex pattern for the keyword bounded by word boundaries
        pattern = re.compile(r'\b' + re.escape(keyword) + r'\b', re.IGNORECASE)
        # Replace matches with the exact uppercase representation
        normalized = pattern.sub(keyword, normalized)
        
    return normalized
