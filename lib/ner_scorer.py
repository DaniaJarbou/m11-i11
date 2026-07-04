"""NER scoring functions -- testable in isolation.

Per the integration spec methodology paragraph (NER F1): exact-match on
(entity_text, entity_label), micro-averaged across documents.

The split between this module and eval_ner.py exists so the scoring logic is
unit-testable without a live backend (see tests/test_learner_methodology.py
and the autograder's test_ner_scorer_micro_f1).
"""
from typing import Dict, List, Sequence, Tuple


def score_document(predictions: Sequence[dict], gold: Sequence[dict]) -> Tuple[int, int, int]:
    """Return (tp, fp, fn) for one document.

    A prediction matches a gold entity iff entity_text AND entity_label are
    equal (string equality on both fields). Each gold entity matches at most
    one prediction; each prediction matches at most one gold entity.
    """
    #  implement per the methodology. Use string equality, not normalized
    # comparison -- the M6 NER pipeline already trims entity text.
    # Track used gold entities to prevent double matching
    matched_gold_indices = set()
    tp = 0
    fp = 0
    
    # Iterate through predicted entities to check for True Positives or False Positives
    for pred in predictions:
        pred_text = pred.get("entity_text")
        pred_label = pred.get("entity_label")
        
        found_match = False
        for idx, g in enumerate(gold):
            if idx in matched_gold_indices:
                continue
                
            # String equality exact-match rule
            if g.get("entity_text") == pred_text and g.get("entity_label") == pred_label:
                tp += 1
                matched_gold_indices.add(idx)
                found_match = True
                break
                
        if not found_match:
            fp += 1
            
    # False Negatives are the gold entities that were never matched
    fn = len(gold) - len(matched_gold_indices)
    
    return tp, fp, fn
    

def compute_micro_f1(
    predictions_by_doc: Dict[str, List[dict]],
    gold_by_doc: Dict[str, List[dict]],
) -> Tuple[float, float, float]:
    """Return (precision, recall, f1) micro-averaged across documents.

    Sum TP / FP / FN over all documents in the gold set, then compute.
    Edge cases per the methodology:
      - If TP + FP == 0, precision is 0.0.
      - If TP + FN == 0, recall is 0.0.
      - If both numerators are 0, F1 is 0.0 (not NaN).
    """
    #  implement per the methodology.
    total_tp = 0
    total_fp = 0
    total_fn = 0
    
    # Accumulate TP, FP, FN counts across all documents in the gold set
    for doc_id, gold_entities in gold_by_doc.items():
        pred_entities = predictions_by_doc.get(doc_id, [])
        tp, fp, fn = score_document(pred_entities, gold_entities)
        total_tp += tp
        total_fp += fp
        total_fn += fn
        
    # Handle NaN / division-by-zero edge cases for precision
    if total_tp + total_fp == 0:
        precision = 0.0
    else:
        precision = total_tp / (total_tp + total_fp)
        
    # Handle NaN / division-by-zero edge cases for recall
    if total_tp + total_fn == 0:
        recall = 0.0
    else:
        recall = total_tp / (total_tp + total_fn)
        
    # Handle NaN / division-by-zero edge cases for F1 score
    if precision + recall == 0.0:
        f1 = 0.0
    else:
        f1 = 2 * precision * recall / (precision + recall)
        
    return precision, recall, f1
