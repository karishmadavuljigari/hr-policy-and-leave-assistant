
import json
from pathlib import Path

from app.rag.retrieval_service import search_policy_chunks


BASE_DIR = Path(__file__).resolve().parent
GOLDEN_SET = BASE_DIR / "retrieval_golden_set.json"
RESULTS_DIR = BASE_DIR / "results"
RESULTS_FILE = RESULTS_DIR / "retrieval_baseline.json"

TOP_K = 5


def main():
    with GOLDEN_SET.open("r", encoding="utf-8") as file:
        questions = json.load(file)

    results = []

    for item in questions:
        retrieved = search_policy_chunks(
            question=item["question"],
            user_role=item["role"],
            limit=TOP_K,
        )

        retrieved_ids = [chunk["chunk_id"] for chunk in retrieved]
        expected_id = item["expected_chunk_id"]

        rank = (
            retrieved_ids.index(expected_id) + 1
            if expected_id in retrieved_ids
            else None
        )

        results.append(
            {
                "id": item["id"],
                "role": item["role"],
                "question": item["question"],
                "expected_document": item["expected_document"],
                "expected_chunk_id": expected_id,
                "retrieved_chunk_ids": retrieved_ids,
                "expected_rank": rank,
                "hit_at_1": rank is not None and rank <= 1,
                "hit_at_3": rank is not None and rank <= 3,
                "hit_at_5": rank is not None and rank <= 5,
            }
        )

        print(
            f"{item['id']}: expected={expected_id}, "
            f"rank={rank}, retrieved={retrieved_ids}"
        )

    total = len(results)

    recall_at_1 = sum(r["hit_at_1"] for r in results) / total
    recall_at_3 = sum(r["hit_at_3"] for r in results) / total
    recall_at_5 = sum(r["hit_at_5"] for r in results) / total

    mrr_at_5 = sum(
        1 / r["expected_rank"] if r["expected_rank"] else 0
        for r in results
    ) / total

    metrics = {
        "total_questions": total,
        "recall_at_1": round(recall_at_1, 4),
        "recall_at_3": round(recall_at_3, 4),
        "recall_at_5": round(recall_at_5, 4),
        "mrr_at_5": round(mrr_at_5, 4),
    }

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    output = {
        "metrics": metrics,
        "results": results,
    }

    with RESULTS_FILE.open("w", encoding="utf-8") as file:
        json.dump(output, file, indent=2)

    print("\nBASELINE METRICS")
    print(json.dumps(metrics, indent=2))
    print(f"\nResults saved to: {RESULTS_FILE}")


if __name__ == "__main__":
    main()
