
def build_policy_context(results: list[dict]) -> tuple[str, list[dict]]:
    """
    Build the LLM context and source reference list.

    Source IDs are assigned in the same order as the context.
    """

    if not results:
        return "", []

    context_parts = []
    sources = []

    for index, result in enumerate(results, start=1):
        source_id = f"S{index}"

        source = {
            "source_id": source_id,
            "policy_name": result.get("policy_name", "Unknown"),
            "source": result.get("source", "Unknown"),
            "chunk_id": result.get("chunk_id", "Unknown"),
            "text": result.get("text", ""),
            "reranker_score": result.get("reranker_score"),
        }

        sources.append(source)

        context_parts.append(
            f"""
                [{source_id}]
                Policy: {source["policy_name"]}
                Source document: {source["source"]}
                Chunk ID: {source["chunk_id"]}

                Policy content:
                {source["text"]}
                """
        )

    return "\n".join(context_parts), sources
