import logging
from time import perf_counter

from src.tools.claim_tools import (
    get_claim_status,
    get_claim_details,
)
from src.tools.document_tools import (
    get_claim_documents,
    analyze_claim_documents,
)
from src.tools.policy_tools import (
    get_policy_status,
    get_policy_details,
)

logger = logging.getLogger(__name__)

# Only registered tools can be executed through this module.
TOOL_REGISTRY = {
    "get_claim_status": get_claim_status,
    "get_claim_details": get_claim_details,
    "get_claim_documents": get_claim_documents,
    "analyze_claim_documents": analyze_claim_documents,
    "get_policy_status": get_policy_status,
    "get_policy_details": get_policy_details,
}


def execute_tool(tool_name: str, **kwargs):
    """
    Execute an explicitly registered business tool.

    Logs execution metadata without writing raw customer identifiers
    or other argument values to the application log.
    """

    tool = TOOL_REGISTRY.get(tool_name)

    if tool is None:
        raise ValueError(f"Tool '{tool_name}' is not registered.")

    start_time = perf_counter()

    logger.info(
        "Tool execution started | tool=%s | argument_names=%s",
        tool_name,
        list(kwargs.keys()),
    )

    try:
        result = tool(**kwargs)

        duration_ms = round(
            (perf_counter() - start_time) * 1000,
            2,
        )

        logger.info(
            "Tool execution completed | tool=%s | duration_ms=%s",
            tool_name,
            duration_ms,
        )

        return result

    except Exception:
        duration_ms = round(
            (perf_counter() - start_time) * 1000,
            2,
        )

        logger.exception(
            "Tool execution failed | tool=%s | duration_ms=%s",
            tool_name,
            duration_ms,
        )

        raise