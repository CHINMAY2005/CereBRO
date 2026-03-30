"""
RAG Evaluation Pipeline
=======================
Evaluates the retrieval quality of the RAG system using:
  - Precision@K   : fraction of retrieved docs that are relevant
  - Recall@K      : fraction of relevant docs that were retrieved
  - MRR           : Mean Reciprocal Rank (how early the first relevant hit appears)
  - Keyword Hit%  : whether expected keywords appear in retrieved text
  - Latency       : retrieval speed in milliseconds

Usage:
    python -m eval.evaluate_rag                # Run full evaluation
    python -m eval.evaluate_rag --top_k 5      # Custom top_k
    python -m eval.evaluate_rag --verbose       # Show per-query details
"""

import json
import time
import sys
import os
import argparse
from pathlib import Path

# Ensure the project root is on sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.rag import retrieve_context, vector_store
from app.logger import get_logger

log = get_logger("eval")


def load_dataset(path: str = None) -> list[dict]:
    """Load evaluation dataset from JSON file."""
    if path is None:
        path = Path(__file__).parent / "eval_dataset.json"
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def evaluate_query(query_item: dict, top_k: int = 5, rerank_top_k: int = 3) -> dict:
    """
    Evaluate a single query against ground truth.
    Returns a dict with all metrics for this query.
    """
    query = query_item["query"]
    expected_sources = [s.lower() for s in query_item["expected_sources"]]
    expected_keywords = [kw.lower() for kw in query_item.get("expected_keywords", [])]

    # Time the retrieval
    t0 = time.perf_counter()
    results = retrieve_context(query, top_k=top_k, rerank_top_k=rerank_top_k)
    latency_ms = round((time.perf_counter() - t0) * 1000, 1)

    if not results:
        return {
            "id": query_item["id"],
            "query": query,
            "precision_at_k": 0.0,
            "recall_at_k": 0.0,
            "reciprocal_rank": 0.0,
            "keyword_hit_rate": 0.0,
            "latency_ms": latency_ms,
            "retrieved_count": 0,
            "relevant_count": 0,
            "retrieved_sources": [],
        }

    # Get retrieved sources
    retrieved_sources = [r.get("source", "").lower() for r in results]

    # Precision@K: fraction of retrieved docs that match expected sources
    relevant_hits = sum(1 for src in retrieved_sources if src in expected_sources)
    precision = relevant_hits / len(retrieved_sources) if retrieved_sources else 0.0

    # Recall@K: fraction of expected sources that appear in retrieved results
    found_expected = sum(1 for exp in expected_sources if exp in retrieved_sources)
    recall = found_expected / len(expected_sources) if expected_sources else 0.0

    # MRR: reciprocal rank of the first relevant result
    reciprocal_rank = 0.0
    for i, src in enumerate(retrieved_sources):
        if src in expected_sources:
            reciprocal_rank = 1.0 / (i + 1)
            break

    # Keyword Hit Rate: what fraction of expected keywords appear in retrieved text
    all_text = " ".join(r.get("text", "") for r in results).lower()
    keyword_hits = sum(1 for kw in expected_keywords if kw in all_text)
    keyword_hit_rate = keyword_hits / len(expected_keywords) if expected_keywords else 0.0

    return {
        "id": query_item["id"],
        "query": query,
        "precision_at_k": round(precision, 4),
        "recall_at_k": round(recall, 4),
        "reciprocal_rank": round(reciprocal_rank, 4),
        "keyword_hit_rate": round(keyword_hit_rate, 4),
        "latency_ms": latency_ms,
        "retrieved_count": len(results),
        "relevant_count": relevant_hits,
        "retrieved_sources": [r.get("source", "?") for r in results],
    }


def run_evaluation(top_k: int = 5, rerank_top_k: int = 3, verbose: bool = False) -> dict:
    """
    Run full evaluation across all queries in the dataset.
    Returns aggregate metrics.
    """
    dataset = load_dataset()
    doc_count = vector_store.count()

    print("\n" + "=" * 70)
    print("  RAG EVALUATION PIPELINE")
    print("=" * 70)
    print(f"  Documents in store : {doc_count} chunks")
    print(f"  Eval queries       : {len(dataset)}")
    print(f"  top_k={top_k}, rerank_top_k={rerank_top_k}")
    print("=" * 70 + "\n")

    all_results = []
    for item in dataset:
        result = evaluate_query(item, top_k=top_k, rerank_top_k=rerank_top_k)
        all_results.append(result)

        if verbose:
            status = "✅" if result["precision_at_k"] > 0 else "❌"
            print(f"  {status} [{result['id']}] {result['query'][:55]}")
            print(f"     Precision@K={result['precision_at_k']:.2f}  "
                  f"Recall@K={result['recall_at_k']:.2f}  "
                  f"MRR={result['reciprocal_rank']:.2f}  "
                  f"Keywords={result['keyword_hit_rate']:.0%}  "
                  f"Latency={result['latency_ms']}ms")
            print(f"     Retrieved: {result['retrieved_sources']}")
            print()

    # Aggregate metrics
    n = len(all_results)
    avg_precision = sum(r["precision_at_k"] for r in all_results) / n
    avg_recall = sum(r["recall_at_k"] for r in all_results) / n
    avg_mrr = sum(r["reciprocal_rank"] for r in all_results) / n
    avg_keyword_hit = sum(r["keyword_hit_rate"] for r in all_results) / n
    avg_latency = sum(r["latency_ms"] for r in all_results) / n
    total_relevant = sum(1 for r in all_results if r["precision_at_k"] > 0)

    summary = {
        "total_queries": n,
        "queries_with_hits": total_relevant,
        "hit_rate": round(total_relevant / n, 4),
        "avg_precision_at_k": round(avg_precision, 4),
        "avg_recall_at_k": round(avg_recall, 4),
        "mean_reciprocal_rank": round(avg_mrr, 4),
        "avg_keyword_hit_rate": round(avg_keyword_hit, 4),
        "avg_latency_ms": round(avg_latency, 1),
        "config": {
            "top_k": top_k,
            "rerank_top_k": rerank_top_k,
            "doc_count": doc_count,
        },
        "per_query": all_results,
    }

    # Print summary table
    print("\n" + "=" * 70)
    print("  EVALUATION RESULTS")
    print("=" * 70)
    print(f"  {'Metric':<30} {'Value':>10}")
    print("  " + "-" * 42)
    print(f"  {'Hit Rate':<30} {summary['hit_rate']:>9.0%}")
    print(f"  {'Avg Precision@K':<30} {summary['avg_precision_at_k']:>10.4f}")
    print(f"  {'Avg Recall@K':<30} {summary['avg_recall_at_k']:>10.4f}")
    print(f"  {'Mean Reciprocal Rank (MRR)':<30} {summary['mean_reciprocal_rank']:>10.4f}")
    print(f"  {'Avg Keyword Hit Rate':<30} {summary['avg_keyword_hit_rate']:>9.0%}")
    print(f"  {'Avg Latency':<30} {summary['avg_latency_ms']:>8.1f}ms")
    print("=" * 70)

    # Save results to file
    output_path = Path(__file__).parent / "eval_results.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print(f"\n  📄 Full results saved to: {output_path}\n")

    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Evaluate RAG retrieval quality")
    parser.add_argument("--top_k", type=int, default=5, help="Number of results to retrieve")
    parser.add_argument("--rerank_top_k", type=int, default=3, help="Number of results after reranking")
    parser.add_argument("--verbose", "-v", action="store_true", help="Show per-query details")
    args = parser.parse_args()

    run_evaluation(top_k=args.top_k, rerank_top_k=args.rerank_top_k, verbose=args.verbose)
