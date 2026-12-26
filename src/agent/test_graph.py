
from src.agent.graph import build_graph


def test_insurance_graph():
    app = build_graph()

    test_cases = [
        {
            "question": "What is the status of my claim CLM300500?",
            "expected_intent": "claim_status",
            "claim_id": "CLM300500",
        },
        {
            "question": "Show me the details of claim CLM300500",
            "expected_intent": "claim_details",
            "claim_id": "CLM300500",
        },
        {
            "question": "Are there any missing documents for claim CLM300500?",
            "expected_intent": "document_analysis",
            "claim_id": "CLM300500",
        },
        {
            "question": "Does Motor Protect Comprehensive cover accidental damage for claim CLM300500?",
            "expected_intent": "claim_and_policy_analysis",
            "claim_id": "CLM300500",
        },
        {
            "question": "Does Health Secure Plus cover maternity?",
            "expected_intent": "policy_qa",
            "claim_id": None,
        },
        {
            "question": "Hello, how are you?",
            "expected_intent": "general",
            "claim_id": None,
        },
    ]

    for case in test_cases:
        print("\n" + "=" * 70)
        print("USER QUERY:", case["question"])

        initial_state = {
            "question": case["question"],
            "intent": None,
            "claim_id": None,
            "policy_name": None,
            "tool_result": None,
            "retrieved_context": None,
            "answer": None,
            "sources": [],
            "error": None,
        }

        try:
            result = app.invoke(initial_state)

            print("EXPECTED INTENT:", case["expected_intent"])
            print("ACTUAL INTENT:", result.get("intent"))
            print("ROUTING:", 
                  "PASS" if result.get("intent") == case["expected_intent"]
                  else "FAIL")

            print("\nANSWER:")
            print(result.get("answer"))

            if result.get("sources"):
                print("\nSOURCES:")
                for source in result["sources"]:
                    print(
                        source.get("source_id"),
                        source.get("policy_name"),
                        source.get("source"),
                    )

            if result.get("error"):
                print("\nERROR:", result["error"])

        except Exception as e:
            print("ERROR:", repr(e))


if __name__ == "__main__":
    test_insurance_graph()
