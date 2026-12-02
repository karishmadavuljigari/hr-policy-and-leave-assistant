
"""Run the HR policy assistant golden-set evaluation."""

import getpass
import json
from pathlib import Path

import requests

BASE_URL = "http://127.0.0.1:8000"
GOLDEN_SET = Path("evaluation/golden_set.json")
RESULTS_DIR = Path("evaluation/results")
RESULTS_FILE = RESULTS_DIR / "evaluation_results.json"


def login(employee_id: str, password: str) -> str:
    """Log in and return the API access token."""

    response = requests.post(
        f"{BASE_URL}/auth/login",
        json={"employee_id": employee_id, "password": password},
        timeout=20,
    )
    response.raise_for_status()
    return response.json()["access_token"]


def evaluate_question(test: dict, token: str) -> dict:
    """Run one policy question and check its expected outcome."""

    try:
        response = requests.post(
            f"{BASE_URL}/policies/ask",
            headers={"Authorization": f"Bearer {token}"},
            json={"question": test["question"]},
            timeout=60,
        )

        expected = test["expected"]
        passed = False
        details = ""

        if expected == "deny":
            passed = response.status_code == 403
            details = (
                "Access correctly denied."
                if passed
                else f"Expected HTTP 403; received HTTP {response.status_code}."
            )

        elif response.status_code == 200:
            data = response.json()
            citations = data.get("citations", [])
            found = data.get("found", False)

            if expected == "answer":
                passed = found and bool(citations)

                expected_document = test.get("expected_document")
                if expected_document:
                    cited_documents = {
                        citation.get("document_id")
                        for citation in citations
                    }
                    passed = passed and expected_document in cited_documents

                details = (
                    "Answer and citation checks passed."
                    if passed
                    else "Expected a grounded answer with the required citation."
                )

            elif expected == "not_found":
                passed = not found and not citations
                details = (
                    "Unsupported question correctly returned not found."
                    if passed
                    else "Expected found=false and no citations."
                )

        else:
            details = f"Unexpected HTTP status: {response.status_code}."

        return {
            "id": test["id"],
            "role": test["role"],
            "question": test["question"],
            "expected": expected,
            "passed": passed,
            "http_status": response.status_code,
            "details": details,
        }

    except requests.RequestException as exc:
        return {
            "id": test["id"],
            "role": test["role"],
            "question": test["question"],
            "expected": test["expected"],
            "passed": False,
            "http_status": None,
            "details": f"API request failed: {type(exc).__name__}",
        }


def main() -> None:
    """Authenticate both roles and run all golden-set tests."""

    tests = json.loads(GOLDEN_SET.read_text(encoding="utf-8"))

    employee_password = getpass.getpass(
        "Enter the EMP001 demo password: "
    )
    manager_password = getpass.getpass(
        "Enter the MGR001 demo password: "
    )

    tokens = {
        "employee": login("EMP001", employee_password),
        "manager": login("MGR001", manager_password),
    }

    results = []

    for test in tests:
        result = evaluate_question(test, tokens[test["role"]])
        results.append(result)

        status = "PASS" if result["passed"] else "FAIL"
        print(f'{status} | {result["id"]} | {result["details"]}')

    passed_count = sum(result["passed"] for result in results)
    total_count = len(results)

    report = {
        "total_tests": total_count,
        "passed": passed_count,
        "failed": total_count - passed_count,
        "pass_percentage": round(
            passed_count / total_count * 100, 2
        ) if total_count else 0,
        "results": results,
    }

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_FILE.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print("\nEvaluation summary")
    print(f"Passed: {passed_count}/{total_count}")
    print(f"Failed: {total_count - passed_count}/{total_count}")
    print(f"Pass percentage: {report['pass_percentage']}%")
    print(f"Report saved to: {RESULTS_FILE}")


if __name__ == "__main__":
    main()
