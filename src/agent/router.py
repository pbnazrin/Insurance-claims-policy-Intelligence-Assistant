# This is not used. Routing i based on intent classifier
import re

POLICY_NAMES = [
    "Health Secure Plus",
    "Maternity Protect",
    "Family Care Gold",
    "Senior Health Shield",
    "Critical Care Elite",
    "Motor Protect Comprehensive",
    "Car Shield Plus",
    "Two Wheeler Secure",
    "Global Travel Secure",
    "Student Travel Protect",
]


def route_question(question: str) -> dict:
    print("new")
    question_lower = question.lower()

    claim_match = re.search(
        r"\bCLM\d+\b", question, re.IGNORECASE
    )
    claim_id = claim_match.group(0).upper() if claim_match else None

    policy_name = next(
        (name for name in POLICY_NAMES
         if name.lower() in question_lower),
        None,
    )

    document_keywords = [
        "document", "documents", "missing", "upload",
        "uploaded", "verification", "verified",
        "pending", "rejected"
    ]

    policy_keywords = [
        "cover", "coverage", "covered", "exclusion",
    "waiting period", "maternity", "benefit",
    "policy", "pre-existing", "pre existing",
    "preexisting", "pre-existing disease",
    "pre-existing condition"
    ]

    claim_detail_keywords = [
        "details", "customer", "hospital",
        "amount", "diagnosis"
    ]

    has_document_intent = any(
        word in question_lower for word in document_keywords
    )

    has_policy_intent = any(
        word in question_lower for word in policy_keywords
    )

    has_claim_detail_intent = any(
        word in question_lower for word in claim_detail_keywords
    )

    if claim_id and has_document_intent:
        intent = "document_analysis"

    elif claim_id and has_policy_intent and any(
        word in question_lower for word in [
            "analyze", "analyse", "assess", "eligible"
        ]
    ):
        intent = "claim_and_policy_analysis"

    elif claim_id and has_claim_detail_intent:
        intent = "claim_details"

    elif claim_id:
        intent = "claim_status"

    elif has_policy_intent:
        intent = "policy_qa"

    else:
        intent = "general"
    print("new")
    return {
        "intent": intent,
        "claim_id": claim_id,
        "policy_name": policy_name,
    }
