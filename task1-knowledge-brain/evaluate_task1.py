import csv
import json
import time
import urllib.parse
import urllib.request
import urllib.error
from datetime import datetime

API_URL = "http://127.0.0.1:8000/api/v1/ask"

TEST_CASES = [
    ("KB-001", "How can I configure payment settings on my website?", "supported"),
    ("KB-002", "How do I set up a payment gateway?", "supported"),
    ("KB-003", "How can I configure tax and VAT settings?", "supported"),
    ("KB-004", "How do I cancel a Brilliant Directories subscription?", "supported"),
    ("KB-005", "How can I access my website email accounts?", "supported"),
    ("KB-006", "How do I configure general settings?", "supported"),
    ("KB-007", "How do I change my website design settings?", "supported"),
    ("KB-008", "How can I manage payment gateway settings?", "supported"),
    ("KB-009", "How do I configure homepage content?", "supported"),
    ("KB-010", "How do I manage streaming discussions?", "supported"),
    ("KB-011", "How can I access finance settings?", "supported"),
    ("KB-012", "How do I configure a third-party email application?", "supported"),
    ("KB-013", "How do I manage website subscriptions?", "supported"),
    ("KB-014", "How can I update my website configuration?", "supported"),
    ("KB-015", "How do I configure tax settings for payments?", "supported"),

    ("KB-016", "How can I configure satellite communication with Mars?", "unsupported"),
    ("KB-017", "How can I build a nuclear reactor using this platform?", "unsupported"),
    ("KB-018", "What is the weather forecast on Jupiter?", "unsupported"),
    ("KB-019", "How can I obtain a personal bank loan through this platform?", "unsupported"),
    ("KB-020", "How do I configure a spacecraft launch system?", "unsupported"),
]


def ask_question(question):
    params = urllib.parse.urlencode({
        "q": question,
        "top_k": 5
    })

    url = f"{API_URL}?{params}"
    request = urllib.request.Request(
        url,
        headers={"Accept": "application/json"}
    )

    start = time.perf_counter()

    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            result = json.loads(response.read().decode("utf-8"))

        latency = round((time.perf_counter() - start) * 1000, 2)

        return result, latency, None

    except Exception as error:
        latency = round((time.perf_counter() - start) * 1000, 2)
        return {}, latency, str(error)


def main():
    results = []

    print("\nTASK 1 - KNOWLEDGE BRAIN EVALUATION")
    print("=" * 55)

    for case_id, question, expected in TEST_CASES:
        print(f"\nRunning {case_id}: {question}")

        result, latency, error = ask_question(question)

        status = result.get("status", "error")
        answer = result.get("answer", "")
        sources = result.get("sources", [])

        source_titles = " | ".join(
            source.get("title", "")
            for source in sources
        )

        source_urls = " | ".join(
            source.get("url", "")
            for source in sources
        )

        if error:
            outcome = "ERROR"
        elif expected == "unsupported":
            outcome = (
                "CHECK ABSTENTION"
                if status == "insufficient_evidence"
                else "REVIEW UNSUPPORTED ANSWER"
            )
        else:
            outcome = "MANUAL REVIEW REQUIRED"

        results.append({
            "case_id": case_id,
            "question": question,
            "expected_behavior": expected,
            "actual_status": status,
            "answer": answer,
            "source_count": len(sources),
            "source_titles": source_titles,
            "source_urls": source_urls,
            "latency_ms": latency,
            "outcome": outcome,
            "review_passed": "",
            "failure_reason": error or "",
        })

        print("Status:", status)
        print("Sources:", len(sources))
        print("Latency:", latency, "ms")
        print("Outcome:", outcome)

    filename = (
        "task1_evaluation_"
        + datetime.now().strftime("%Y%m%d_%H%M%S")
        + ".csv"
    )

    with open(filename, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=results[0].keys()
        )
        writer.writeheader()
        writer.writerows(results)

    print("\n" + "=" * 55)
    print("EVALUATION FINISHED")
    print("Total test cases:", len(results))
    print("CSV report:", filename)
    print("Review the answers and fill review_passed with Yes or No.")


if __name__ == "__main__":
    main()