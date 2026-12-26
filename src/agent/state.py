from typing import TypedDict, Optional


class InsuranceAgentState(TypedDict, total=False):

    question: str

    intent: Optional[str]

    claim_id: Optional[str]

    policy_id: Optional[str]

    policy_name: Optional[str]

    tool_result: Optional[dict]

    retrieved_context: Optional[str]

    answer: Optional[str]

    sources: Optional[list]

    error: Optional[str]