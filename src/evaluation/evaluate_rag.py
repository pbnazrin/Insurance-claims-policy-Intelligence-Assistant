
import csv
import json
from pathlib import Path

from src.agent.intent_classifier import IntentClassifier
from src.rag.policy_qa import PolicyQA


BASE_DIR = Path(__file__).resolve().parents[2]

EVALUATION_FILE = (
    BASE_DIR
    / "data"
    / "raw"
    / "evaluation_questions.csv"
)

OUTPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "rag_evaluation_results.csv"
)


def load_questions():
    with open(
        EVALUATION_FILE,
        "r",
        encoding="utf-8-sig",
        newline="",
    ) as file:
        return list(csv.DictReader(file))


def evaluate():

    questions = load_questions()

    classifier = IntentClassifier()
    policy_qa = PolicyQA()

    results = []

    for item in questions:

        evaluation_id = item["evaluation_id"]
        policy_name = item["product_name"]
        question = item["question"]
        expected_answer = item["expected_answer"]

        print(f"\nEvaluating {evaluation_id}: {question}")

        # 1. Evaluate intent classification.
        intent_result = classifier.classify(question)

        predicted_intent = intent_result["intent"]

        # All five supplied questions are policy coverage questions.
        expected_intent = "policy_qa"

        # 2. Run policy RAG using the expected policy.
        qa_result = policy_qa.answer(
            question=question,
            policy_name=policy_name,
        )

        sources = qa_result.get("sources", [])

        print("\n" + "=" * 60)
        print(f"Evaluation ID : {evaluation_id}")
        print(f"Expected policy: {policy_name}")
        print(f"QA status     : {qa_result.get('status')}")

        print(f"Sources count : {len(sources)}")

        for source in sources:
            print(
                f"Policy: {source.get('policy_name')} | "
                f"Chunk: {source.get('chunk_id')} | "
                f"Source ID: {source.get('source_id')}"
            )

        print("Generated answer:")
        print(qa_result.get("answer"))

        print("Citation validation:")
        print(qa_result.get("citation_validation"))

        retrieved_policies = sorted({
            source.get("policy_name", "Unknown")
            for source in sources
        })

        # 3. Check whether retrieved sources belong to
        # the requested policy.
        policy_filter_pass = (
            bool(sources)
            and all(
                source.get("policy_name") == policy_name
                for source in sources
            )
        )

        # 4. Record citation validation.
        citation_result = (
            qa_result.get("citation_validation") or {}
        )

        citation_valid = citation_result.get("valid", False)

        # 5. Store results for review.
        result = {
            "evaluation_id": evaluation_id,
            "question": question,
            "product_name": policy_name,
            "expected_answer": expected_answer,
            "expected_intent": expected_intent,
            "predicted_intent": predicted_intent,
            "routing_pass": predicted_intent == expected_intent,
            "retrieved_policies": json.dumps(retrieved_policies),
            "policy_filter_pass": policy_filter_pass,
            "generated_answer": qa_result.get("answer", ""),
            "status": qa_result.get("status", "unknown"),
            "citation_valid": citation_valid,
            "cited_ids": json.dumps(
                citation_result.get("cited_ids", [])
            ),
            "retrieved_chunk_ids": json.dumps([
                source.get("chunk_id")
                for source in sources
            ]),
            "manual_answer_review": "",
            "manual_faithfulness_review": "",
        }

        results.append(result)

        print(f"Intent: {predicted_intent}")
        print(f"Retrieved policies: {retrieved_policies}")
        print(f"Status: {result['status']}")
        print(f"Answer: {result['generated_answer']}")

    # 6. Export results.
    if results:
        with open(
            OUTPUT_FILE,
            "w",
            encoding="utf-8",
            newline="",
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=results[0].keys(),
            )

            writer.writeheader()
            writer.writerows(results)

    # 7. Print summary.
    total = len(results)

    routing_passes = sum(
        row["routing_pass"] for row in results
    )

    filtering_passes = sum(
        row["policy_filter_pass"] for row in results
    )

    citation_passes = sum(
        row["citation_valid"] for row in results
    )

    print("\n" + "=" * 60)
    print("RAG EVALUATION SUMMARY")
    print("=" * 60)

    print(f"Total questions       : {total}")
    print(f"Routing accuracy      : {routing_passes}/{total}")
    print(f"Policy filtering      : {filtering_passes}/{total}")
    print(f"Citation validity     : {citation_passes}/{total}")

    print(f"\nResults saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    evaluate()
