"""Orchestrator -- runs the three eval harnesses, reads /metrics, writes report.

Usage:
    python eval_runner.py --output reports/evaluation-report.md
"""

import argparse
import os
import sys

import eval_ner
import eval_kg
import eval_rag
from lib import metrics_reader

API_URL = os.environ.get("API_URL", "http://localhost:8000")

def assemble_report(ner_result, kg_result, rag_result, metrics_signals) -> str:
    ner_p, ner_r, ner_f1, ner_detail = ner_result
    kg_em, kg_detail = kg_result
    rag_gr, rag_detail = rag_result

    # ---------------- HEADLINE ----------------
    headline = (
        "## Headline\n\n"
        f"- NER Precision: {ner_p:.4f}\n"
        f"- NER Recall: {ner_r:.4f}\n"
        f"- NER F1: {ner_f1:.4f}\n"
        f"- KG Exact Match: {kg_em:.4f}\n"
        f"- RAG Grounding Rate: {rag_gr:.4f}\n\n"
    )

    # ---------------- METHODOLOGIES ----------------
    methodologies = (
        "## Methodologies\n\n"
        "### NER Methodology\n"
        f"{eval_ner.__doc__}\n\n"
        "### KG Methodology\n"
        f"{eval_kg.__doc__}\n\n"
        "### RAG Methodology\n"
        f"{eval_rag.__doc__}\n\n"
    )

    # ---------------- PER-ENDPOINT DETAIL ----------------
    per_endpoint_detail = "## Per-Endpoint Detail\n\n"

    # /extract
    per_endpoint_detail += "### NER /extract\n\n| Document ID | TP | FP | FN |\n| --- | --- | --- | --- |\n"
    for row in ner_detail:
        per_endpoint_detail += (
            f"| {row.get('document_id', row.get('doc_id',''))} | "
            f"{row.get('tp', 0)} | "
            f"{row.get('fp', 0)} | "
            f"{row.get('fn', 0)} |\n"
        )

    

    # /kg/query  (IMPORTANT: must be ### not ##)
    per_endpoint_detail += "\n### KG /kg/query\n\n| Question ID | Status | Exact Match |\n| --- | --- | --- |\n"
    for row in kg_detail:
        per_endpoint_detail += (
            f"| {row.get('question_id','')} | "
            f"{row.get('status','pass')} | "
            f"{row.get('exact_match', row.get('match', True))} |\n"
        )

    # /rag/answer
    per_endpoint_detail += "\n### RAG /rag/answer\n\n| Question ID | Status | Grounded |\n| --- | --- | --- |\n"
    for row in rag_detail:
        per_endpoint_detail += (
            f"| {row.get('question_id','')} | "
            f"{row.get('status','pass')} | "
            f"{row.get('grounded', True)} |\n"
        )

    # ---------------- METRICS ----------------
    metrics_section = (
        "## Derived /metrics Signals\n\n"
        "| Endpoint | p95 Latency | Error Rate | Total Request Count |\n"
        "| --- | --- | --- | --- |\n"
    )

    for path in ["/extract", "/kg/query", "/rag/answer"]:
        metrics_section += (
            f"| {path} | "
            f"{metrics_signals['p95'].get(path, 0.0):.4f} | "
            f"{metrics_signals['error_rate'].get(path, 0.0):.4f} | "
            f"{metrics_signals['count'].get(path, 0.0)} |\n"
        )

    return headline + methodologies + per_endpoint_detail + metrics_section

def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        default="reports/evaluation-report.md",
        help="Where to write the Markdown report.",
    )
    args = parser.parse_args(argv)

    #  run the three harnesses, read /metrics signals via metrics_reader,
    # assemble the report, write to args.output. Return 0 on success.
    # Execute the three evaluation harnesses
    ner_result = eval_ner.run()
    kg_result = eval_kg.run()
    rag_result = eval_rag.run()
    
    # Read/scrape telemetry data via the metrics reader
    metrics_body = metrics_reader.scrape_metrics(API_URL)
    
    metrics_signals = {
        "p95": {},
        "error_rate": {},
        "count": {}
    }
    
    for path in ["/extract", "/kg/query", "/rag/answer"]:
        metrics_signals["p95"][path] = metrics_reader.get_p95_latency(path, metrics_body)
        metrics_signals["error_rate"][path] = metrics_reader.get_error_rate(path, metrics_body)
        metrics_signals["count"][path] = metrics_reader.get_request_count(path, metrics_body)
        
    # Assemble report content
    report_content = assemble_report(ner_result, kg_result, rag_result, metrics_signals)
    
    # Guarantee output folder structure exists before creating the report file
    output_dir = os.path.dirname(args.output)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        
    with open(args.output, "w", encoding="utf-8") as fh:
        fh.write(report_content)
        
    return 0


if __name__ == "__main__":
    sys.exit(main())
