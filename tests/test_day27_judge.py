import json
from pathlib import Path

FIXTURE = (
    Path(__file__).resolve().parents[1]
    / "evaluation"
    / "day27"
    / "fixtures"
    / "judge_outputs.json"
)


def test_day27_judge_agreement():
    with FIXTURE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    results = data["results"]

    assert len(results) == 15

    agreements = sum(
        item["human_label"] == item["judge_label"]
        for item in results
    )

    agreement_rate = agreements / len(results)

    assert agreement_rate >= 0.80
    assert agreements == 15