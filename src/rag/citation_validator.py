
import re


CITATION_PATTERN = re.compile(r"\[(S\d+)\]")


def validate_citations(
    answer: str,
    sources: list[dict],
) -> dict:
    """
    Check that every citation in the answer refers to
    a source actually provided to the LLM.
    """

    available_ids = {
        source["source_id"]
        for source in sources
    }

    cited_ids = set(
        CITATION_PATTERN.findall(answer)
    )

    invalid_ids = cited_ids - available_ids

    return {
        "valid": bool(cited_ids) and not invalid_ids,
        "cited_ids": sorted(cited_ids),
        "invalid_ids": sorted(invalid_ids),
        "missing_citation": not cited_ids,
    }
