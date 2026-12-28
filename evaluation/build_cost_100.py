import json
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

golden_path = Path("evaluation/golden_set.json")
retrieval_path = Path("evaluation/retrieval_golden_set.json")
output_path = Path("evaluation/cost_100_questions.json")
report_path = Path("evaluation/cost_100_report.txt")

golden = json.loads(golden_path.read_text(encoding="utf-8"))
retrieval = json.loads(retrieval_path.read_text(encoding="utf-8"))

# Preserve golden-set expected outcomes and merge retrieval-only questions.
questions = {}
for item in golden:
    questions[item["question"].strip().lower()] = dict(item)

for item in retrieval:
    key = item["question"].strip().lower()
    if key not in questions:
        questions[key] = {
            "role": item["role"],
            "question": item["question"],
            "expected": "answer",
            "expected_document": item["expected_document"],
        }
    elif not questions[key].get("expected_document"):
        questions[key]["expected_document"] = item["expected_document"]

# Additional questions based on the 12 policy documents.
new_questions = [
    ("employee", "POL-001", "What eligibility conditions apply to earned leave?"),
    ("employee", "POL-001", "How should employees submit an earned leave application?"),
    ("employee", "POL-001", "What responsibilities do employees have under the earned leave policy?"),
    ("employee", "POL-001", "What happens when an earned leave request is cancelled?"),
    ("employee", "POL-001", "Who reviews earned leave applications?"),
    ("employee", "POL-002", "Who is eligible for sick leave?"),
    ("employee", "POL-002", "How should employees apply for sick leave?"),
    ("employee", "POL-002", "What are the employee responsibilities when taking sick leave?"),
    ("employee", "POL-002", "Who reviews a sick leave request?"),
    ("employee", "POL-002", "How is sick leave deducted from the leave balance?"),
    ("employee", "POL-003", "Who is eligible for casual leave?"),
    ("employee", "POL-003", "How should casual leave be requested?"),
    ("employee", "POL-003", "How is casual leave deducted from the balance?"),
    ("employee", "POL-003", "What responsibilities do employees have when taking casual leave?"),
    ("employee", "POL-004", "What should employees check before submitting a leave request?"),
    ("employee", "POL-004", "How does the system validate a leave request?"),
    ("employee", "POL-004", "How are employees notified about leave request updates?"),
    ("employee", "POL-004", "Can an AI assistant approve a leave request without a manager?"),
    ("employee", "POL-005", "How can an employee cancel an approved leave request?"),
    ("employee", "POL-005", "What happens when a rejected leave request is cancelled?"),
    ("employee", "POL-005", "What records are maintained for leave cancellations?"),
    ("employee", "POL-006", "How should employees record their attendance?"),
    ("employee", "POL-006", "How should an employee report an absence?"),
    ("employee", "POL-006", "What is considered unauthorised absence?"),
    ("employee", "POL-006", "What attendance responsibilities apply to employees?"),
    ("employee", "POL-007", "What communication requirements apply to remote employees?"),
    ("employee", "POL-007", "What equipment and workspace expectations apply to remote work?"),
    ("employee", "POL-007", "How should remote employees protect confidential information?"),
    ("employee", "POL-007", "What should employees do when their remote-work arrangement changes?"),
    ("employee", "POL-008", "How are changes to the holiday calendar communicated?"),
    ("employee", "POL-008", "What should employees consider when requesting leave around public holidays?"),
    ("employee", "POL-008", "What responsibilities do employees have under the holiday policy?"),
    ("employee", "POL-009", "Which travel expenses are eligible for reimbursement?"),
    ("employee", "POL-009", "What approvals are needed before business travel?"),
    ("employee", "POL-009", "What receipts or evidence should employees submit for expenses?"),
    ("employee", "POL-009", "Who reviews travel reimbursement claims?"),
    ("manager", "POL-010", "How should managers review an employee leave request?"),
    ("manager", "POL-010", "What should managers consider when reviewing team coverage?"),
    ("manager", "POL-010", "How should managers communicate a leave approval decision?"),
    ("manager", "POL-010", "What accountability requirements apply to manager leave decisions?"),
    ("manager", "POL-010", "When should a manager escalate a leave matter to HR?"),
    ("manager", "POL-011", "What principles guide employee performance reviews?"),
    ("manager", "POL-011", "How should managers set performance expectations?"),
    ("manager", "POL-011", "How frequently should regular performance reviews take place?"),
    ("manager", "POL-011", "What should managers do when performance concerns are identified?"),
    ("manager", "POL-011", "What privacy requirements apply to performance records?"),
    ("manager", "POL-011", "What are the manager responsibilities in performance management?"),
    ("manager", "POL-012", "How should workplace conduct concerns initially be reported?"),
    ("manager", "POL-012", "What communication should employees receive during disciplinary procedures?"),
    ("manager", "POL-012", "Who is responsible for confidential disciplinary records?"),
    ("manager", "POL-012", "What responsibilities does HR have during disciplinary procedures?"),
    ("manager", "POL-012", "How should managers escalate a disciplinary concern?"),
    ("manager", "POL-012", "What access restrictions apply to disciplinary information?"),
    ("manager", "POL-010", "How should managers handle a leave request when team coverage is limited?"),
    ("manager", "POL-011", "When should managers involve HR in performance concerns?"),
    ("manager", "POL-012", "What should a manager do if they have a conflict of interest?"),

]

for role, document, question in new_questions:
    key = question.strip().lower()
    if key in questions:
        print("DUPLICATE:", question)

    restricted = document in {"POL-010", "POL-011", "POL-012"}
    restricted = document in {"POL-010", "POL-011", "POL-012"}
    expected = "deny" if restricted and role == "employee" else "answer"
    questions[question.strip().lower()] = {
        "role": role,
        "question": question,
        "expected": expected,
        "expected_document": document,
    }

if len(questions) != 100:
    raise SystemExit(
        f"Expected exactly 100 unique questions; found {len(questions)}. "
        "Check for duplicate questions before continuing."
    )

dataset = []
for number, item in enumerate(questions.values(), start=1):
    dataset.append({
        "id": f"COST{number:03d}",
        "role": item["role"],
        "question": item["question"],
        "expected": item["expected"],
        "expected_document": item.get("expected_document"),
    })

output_path.write_text(
    json.dumps(dataset, indent=2, ensure_ascii=False) + "\n",
    encoding="utf-8",
)

# Paid-equivalent estimates, using the same token assumption for comparison.
from app.services.llm_gateway import calculate_gemini_cost
from app.services.llm_service import (
    get_generation_model,
    get_simple_generation_model,
)

usage = {
    "input_tokens": 1000,
    "output_tokens": 200,
    "thinking_tokens": 0,
    "cached_tokens": 0,
}

primary = calculate_gemini_cost(usage, get_generation_model())
simple = calculate_gemini_cost(usage, get_simple_generation_model())

answer_count = sum(q["expected"] == "answer" for q in dataset)
deny_count = sum(q["expected"] == "deny" for q in dataset)
not_found_count = sum(q["expected"] == "not_found" for q in dataset)

# Conservative upper bound: every question invokes the primary model.
all_primary = primary * 100

# Illustrative mixed scenario: 60% simple and 40% primary.
mixed = simple * Decimal(60) + primary * Decimal(40)

report = [
    "DAY 34 - 100 QUESTION COST ESTIMATE",
    "===================================",
    f"Unique questions: {len(dataset)}",
    f"Expected answers: {answer_count}",
    f"Expected access denials: {deny_count}",
    f"Expected not-found responses: {not_found_count}",
    "",
    "Assumed usage per model call: 1,000 input + 200 output tokens",
    f"Primary model ({get_generation_model()}): ${primary}",
    f"Simple model ({get_simple_generation_model()}): ${simple}",
    "",
    f"100 calls on primary model: ${all_primary}",
    f"Illustrative 60 simple / 40 primary calls: ${mixed}",
    "",
    "These are paid-equivalent estimates, not actual Free Tier charges.",
    "The 60/40 mix is an assumption, not measured routing behavior.",
    "No Gemini API requests were made by this script.",
]
report_path.write_text("\n".join(report) + "\n", encoding="utf-8")

print("\n".join(report))
print(f"\nDataset saved: {output_path}")
print(f"Report saved: {report_path}")
