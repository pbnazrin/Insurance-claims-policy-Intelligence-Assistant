from src.rag.policy_qa import PolicyQA


def main():
    qa = PolicyQA()

    test_questions = [
        {
            "question": "Does Health Secure Plus cover maternity?",
            "policy_name": "Health Secure Plus",
        },
        {
            "question": "Does Health Secure Plus cover dental implants?",
            "policy_name": "Health Secure Plus",
        },
        {
            "question": "What is the waiting period for maternity coverage?",
            "policy_name": "Health Secure Plus",
        },
    ]

    for test in test_questions:
        print("\n" + "=" * 70)
        print("QUESTION:", test["question"])
        print("=" * 70)

        result = qa.answer(
            question=test["question"],
            policy_name=test["policy_name"],
        )

        print("\nANSWER:")
        print(result["answer"])

        print("\nSTATUS:", result["status"])

        print("\nSOURCES:")

        for source in result["sources"]:
            print(
                f"[{source['source_id']}] "
                f"{source['policy_name']} | "
                f"{source['source']} | "
                f"{source['chunk_id']}"
            )


if __name__ == "__main__":
    main()