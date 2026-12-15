import json
from pathlib import Path

from app.services.embedding_service import get_gemini_client
from app.services.llm_service import get_generation_model

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "human_labels.json"
OUTPUT_FILE = BASE_DIR / "judge_outputs.json"

JUDGE_INSTRUCTIONS = """
You are a policy groundedness evaluator.

Compare the supplied AI answer against the supplied policy context.

Return GROUNDED only when every factual claim is supported by the context.

Return NOT_GROUNDED if the answer contradicts the context,
adds unsupported facts, or expands beyond the stated policy.

Do not use outside knowledge.

Return only JSON with:
{
  "label": "GROUNDED or NOT_GROUNDED",
  "reason": "Brief explanation"
}
"""


def main():
    with INPUT_FILE.open("r", encoding="utf-8") as file:
        dataset = json.load(file)

    client = get_gemini_client()
    results = []

    for example in dataset["examples"]:
        prompt = f"""
{JUDGE_INSTRUCTIONS}

Question:
{example['question']}

Policy context:
{example['context']}

AI answer:
{example['answer']}
"""

        response = client.models.generate_content(
            model=get_generation_model(),
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "temperature": 0.0,
            },
        )

        if not response.text:
            raise RuntimeError(
                f"Empty judge response for {example['id']}"
            )

        judge_result = json.loads(response.text)
        label = judge_result.get("label")

        if label not in {"GROUNDED", "NOT_GROUNDED"}:
            raise ValueError(
                f"Invalid judge label for {example['id']}: {label}"
            )

        results.append({
            "id": example["id"],
            "human_label": example["human_label"],
            "judge_label": label,
            "judge_reason": judge_result.get("reason", ""),
        })

        print(
            f"{example['id']}: "
            f"Human={example['human_label']}, "
            f"Judge={label}"
        )

    output = {
        "dataset": "Day 27 LLM judge replay results",
        "model": get_generation_model(),
        "total_examples": len(results),
        "results": results,
    }

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(output, file, indent=2, ensure_ascii=False)

    print(f"\nSaved {len(results)} judge results to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()