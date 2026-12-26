
from langgraph.graph import StateGraph, START, END

from src.agent.state import InsuranceAgentState
from src.agent.router import route_question

from src.tools.claim_tools import (
    get_claim_status,
    get_claim_details,
)

from src.tools.document_tools import analyze_claim_documents

from src.rag.policy_qa import PolicyQA
from src.agent.intent_classifier import IntentClassifier
from src.tools.policy_tools import (
    get_policy_status,
    get_policy_details
)
from src.tools.tool_executor import execute_tool

from src.agent.guardrails import validate_question

_classifier = None



# Initialize PolicyQA only once.
_policy_qa = None




def get_policy_qa():
    global _policy_qa

    if _policy_qa is None:
        _policy_qa = PolicyQA()

    return _policy_qa

def format_amount(value):
    if value is None:
        return "Not available"
    return f"₹{value:,.2f}" if isinstance(value, (int, float)) else str(value)
# --------------------------------------------------
# 1. Router node
# --------------------------------------------------


def get_intent_classifier():
    global _classifier

    if _classifier is None:
        _classifier = IntentClassifier()

    return _classifier

def router_node(state: InsuranceAgentState):
    # routing_result = route_question(state["question"])

    # return {
    #     "intent": routing_result["intent"],
    #     "claim_id": routing_result["claim_id"],
    #     "policy_name": routing_result["policy_name"],
    #     "error": None,
    # }
    
    question = state.get("question", "")

    is_valid, error_message = validate_question(question)

    if not is_valid:
        return {
            "error": error_message,
            "answer": error_message,
            "sources": [],
        }

    result = get_intent_classifier().classify(question)

    return {
        "intent": result["intent"],
        "claim_id": result.get("claim_id"),
        "policy_id": result.get("policy_id"),
        "customer_id": result.get("customer_id"),
        "customer_name": result.get("customer_name"),
        "policy_name": result.get("policy_name"),
        "error": None,
    }


# --------------------------------------------------
# 2. SQL nodes
# --------------------------------------------------

def claim_status_node(state: InsuranceAgentState):
    claim_id = state.get("claim_id")

    if not claim_id:
        return {
            "answer": "Please provide a valid claim ID.",
            "sources": [],
        }

    result = execute_tool(
        "get_claim_status",
        claim_id=claim_id,
    )

    return {
        "tool_result": result,
    }


def claim_details_node(state: InsuranceAgentState):

    claim_id = state.get("claim_id")

    if not claim_id:
        return {
            "answer": "Please provide a valid claim ID.",
            "sources": [],
        }

    result = execute_tool(
        "get_claim_details",
        claim_id=claim_id,
    )

    return {
        "tool_result": result,
    }


def document_analysis_node(state: InsuranceAgentState):
    claim_id = state.get("claim_id")

    if not claim_id:
        return {
            "answer": "Please provide a valid claim ID.",
            "sources": [],
        }

    result = execute_tool(
        "analyze_claim_documents",
        claim_id=claim_id,
    )

    return {
        "tool_result": result,
    }


def policy_status_node(state):
    policy_id = state.get("policy_id")

    if not policy_id:
        return {
            "tool_result": None,
            "answer": "Please provide your policy ID so I can check its status."
        }

    result = execute_tool(
        "get_policy_status",policy_id)

    return {
        "tool_result": result
    }

def policy_details_node(state):
    policy_id = state.get("policy_id")

    if not policy_id:
        return {
            "tool_result": None,
            "answer": "Please provide your policy ID so I can retrieve its details."
        }

    result = execute_tool(
        "get_policy_details",policy_id)

    return {
        "tool_result": result
    }

# --------------------------------------------------
# 3. Policy RAG node
# --------------------------------------------------

def policy_qa_node(state: InsuranceAgentState):
    result = get_policy_qa().answer(
        question=state["question"],
        policy_name=state.get("policy_name"),
    )

    return {
        "answer": result["answer"],
        "sources": result.get("sources", []),
        "tool_result": result,
    }

# --------------------------------------------------
# 3. Combined policy and document node
# --------------------------------------------------

def claim_and_policy_analysis_node(state):
    claim_id = state["claim_id"]

    # 1. Fetch claim and associated policy details from SQL
    claim_result = get_claim_details(claim_id)

    if not claim_result.get("found"):
        return {
            "answer": (
                f"Claim {claim_id} was not found. "
                "Unable to perform combined analysis."
            ),
            "sources": [],
            "tool_result": {
                "claim": claim_result
            }
        }

    # 2. Fetch and analyse claim documents from SQL
    document_result = analyze_claim_documents(claim_id)

    # 3. Get the actual policy name from the claim record
    policy_name = claim_result.get("product_name")

    # 4. Retrieve policy information using RAG
    if policy_name:
        policy_question = (
            f"Does {policy_name} cover "
            f"{claim_result.get('diagnosis_or_loss_type') or 'this type of claim'}? "
            "Explain relevant exclusions, conditions and limitations."
        )

        policy_result = get_policy_qa().answer(
            question=policy_question,
            policy_name=policy_name
        )
    else:
        policy_result = {
            "answer": "The associated policy name is unavailable.",
            "sources": [],
            "status": "insufficient_evidence"
        }

    # 5. Combine all results into one response
    answer = (
        f"Claim Analysis: {claim_id}\n\n"

        f"Claim Status: "
        f"{claim_result.get('claim_status')}\n"

        f"Claim Amount: "
        f"{claim_result.get('claim_amount')}\n"

        f"Approved Amount: "
        f"{claim_result.get('approved_amount')}\n"

        f"Policy: {policy_name or 'Not available'}\n\n"

        f"Document Analysis:\n"
        f"Total Documents: "
        f"{document_result.get('total_documents', 0)}\n"

        f"Verified: "
        f"{len(document_result.get('verified_documents', []))}\n"

        f"Missing: "
        f"{len(document_result.get('missing_documents', []))}\n"

        f"Pending: "
        f"{len(document_result.get('pending_documents', []))}\n"

        f"Rejected: "
        f"{len(document_result.get('rejected_documents', []))}\n\n"

        f"Policy Assessment:\n"
        f"{policy_result.get('answer', 'Policy information unavailable.')}"
    )

    return {
        "answer": answer,
        "sources": policy_result.get("sources", []),
        "tool_result": {
            "claim": claim_result,
            "documents": document_result,
            "policy": policy_result
        }
    }
# --------------------------------------------------
# 4. General question node
# --------------------------------------------------

def general_node(state: InsuranceAgentState):
    if state.get("answer"):
        return {}

    return {
        "answer": "I can help with claim status, claim details, "
                "claim documents, policy information and policy coverage.",
        "sources": [],
    }


# --------------------------------------------------
# 5. Response formatting node
# --------------------------------------------------

def response_node(state: InsuranceAgentState):
    if state.get("answer"):
        return {}

    result = state.get("tool_result", {})

    if not result.get("found"):
        return {
            "answer": result.get(
                "message",
                "The requested information was not found."
            ),
            "sources": [],
        }

    intent = state.get("intent")

    if intent == "claim_status":
        answer = (
            f"Claim {result['claim_id']} is currently "
            f"{result['claim_status']}. "
            f"Claim amount: {result['claim_amount']}. "
            f"Approved amount: {result['approved_amount']}."
        )

    elif intent == "claim_details":
        answer = (
            f"Claim: {result['claim_id']}\n"
            f"Status: {result['claim_status']}\n"
            f"Customer: {result.get('customer_name') or 'Not available'}\n"
            f"Policy: {result.get('product_name') or 'Not available'}\n"
            f"Claim amount: {result['claim_amount']}\n"
            f"Approved amount: {result['approved_amount']}\n"
            f"Hospital: {result.get('hospital_name') or 'Not assigned'}"
        )

    elif intent == "document_analysis":
        answer = (
            f"Document analysis for claim {result['claim_id']}:\n"
            f"Total documents: {result['total_documents']}\n"
            f"Verified: {len(result['verified_documents'])}\n"
            f"Missing: {len(result['missing_documents'])}\n"
            f"Pending: {len(result['pending_documents'])}\n"
            f"Rejected: {len(result['rejected_documents'])}\n"
            f"Unclassified: {len(result['unclassified_documents'])}"
        )

    elif intent == "policy_status":
        answer = (
            f"Policy Status\n"
            f"Policy ID: {result.get('policy_id')}\n"
            f"Product: {result.get('product_name')}\n"
            f"Status: {result.get('policy_status')}\n"
            f"Start Date: {result.get('policy_start_date')}\n"
            f"End Date: {result.get('policy_end_date')}"
        )

    elif intent == "policy_details":
        answer = (
            f"Policy Details\n"
            f"Policy ID: {result.get('policy_id')}\n"
            f"Product: {result.get('product_name')}\n"
            f"Policy Type: {result.get('policy_type')}\n"
            f"Status: {result.get('policy_status')}\n"
            f"Sum Insured: {format_amount(result.get('sum_insured'))}\n"
            f"Annual Premium: {format_amount(result.get('annual_premium'))}\n"
            f"Co-pay: {result.get('co_pay_pct')}%\n"
            f"Deductible: {format_amount(result.get('deductible'))}\n"
            f"Waiting Period: {result.get('waiting_period_days')} days"
        )

    else:
        answer = "The requested information was retrieved successfully."

    return {
        "answer": answer,
        "sources": [],
    }


# --------------------------------------------------
# 6. Conditional routing
# --------------------------------------------------

def select_workflow(state: InsuranceAgentState):
    if state.get("error"):
        return "general"

    # return state.get("intent", "general")

    intent = state["intent"]

    routes = {
        "claim_status": "claim_status",
        "claim_details": "claim_details",
        "document_analysis": "document_analysis",
        "policy_qa": "policy_qa",
        "claim_and_policy_analysis": "claim_and_policy_analysis",
        "policy_status": "policy_status",
        "policy_details": "policy_details",
        "general": "general",
    }

    return routes.get(intent, "general")


# --------------------------------------------------
# 7. Build graph
# --------------------------------------------------

def build_graph():
    workflow = StateGraph(InsuranceAgentState)

    workflow.add_node("router", router_node)

    workflow.add_node("policy_status", policy_status_node)
    workflow.add_node("policy_details", policy_details_node)
    workflow.add_node("claim_status", claim_status_node)
    workflow.add_node("claim_details", claim_details_node)
    workflow.add_node("document_analysis", document_analysis_node)

    workflow.add_node("policy_qa", policy_qa_node)
    workflow.add_node("claim_and_policy_analysis", claim_and_policy_analysis_node)
    workflow.add_node("general", general_node)

    workflow.add_node("response", response_node)

    workflow.add_edge(START, "router")

    workflow.add_conditional_edges(
        "router",
        select_workflow,
        {
            "claim_status": "claim_status",
            "claim_details": "claim_details",
            "document_analysis": "document_analysis",
             "policy_status": "policy_status",
            "policy_details": "policy_details",
            "policy_qa": "policy_qa",
            "claim_and_policy_analysis": "claim_and_policy_analysis",
            "general": "general",
        },
    )

    workflow.add_edge("claim_status", "response")
    workflow.add_edge("claim_details", "response")
    workflow.add_edge("document_analysis", "response")
    workflow.add_edge("policy_status", "response")
    workflow.add_edge("policy_details", "response")

    workflow.add_edge("policy_qa", END)
    workflow.add_edge("claim_and_policy_analysis",END)
    workflow.add_edge("general", END)

    workflow.add_edge("response", END)

    return workflow.compile()


insurance_graph = build_graph()


def ask_insurance_assistant(question: str) -> dict:
    initial_state = {
        "question": question,
        "intent": None,
        "claim_id": None,
        "policy_id": None,
        "policy_name": None,
        "tool_result": None,
        "retrieved_context": None,
        "answer": None,
        "sources": [],
        "error": None,
    }

    try:
        result = insurance_graph.invoke(initial_state)
        return result

    except Exception as exc:
        return {
            "question": question,
            "answer": "I encountered an error while processing your request.",
            "sources": [],
            "error": str(exc),
        }
