from src.rag.hybrid_retriever import HybridPolicyRetriever
from src.rag.reranker import PolicyReranker


def main():

    query = "What is the waiting period for maternity coverage?"

    print("=" * 70)
    print("END-TO-END POLICY RETRIEVAL")
    print("=" * 70)

    print(f"\nQuery: {query}")

    # ---------------------------------------------------------
    # 1. Hybrid retrieval
    # ---------------------------------------------------------

    hybrid_retriever = HybridPolicyRetriever()

    candidates = hybrid_retriever.search(
        query=query,
        top_k=5,
    )

    print("\nHYBRID CANDIDATES")
    print("=" * 70)

    for index, candidate in enumerate(
        candidates,
        start=1,
    ):

        print(
            f"\n{index}. "
            f"{candidate['policy_name']} | "
            f"RRF={candidate['rrf_score']:.6f}"
        )

        print(candidate["text"])

    # ---------------------------------------------------------
    # 2. Reranking
    # ---------------------------------------------------------

    reranker = PolicyReranker()

    final_results = reranker.rerank(
        query=query,
        candidates=candidates,
        top_k=3,
    )

    print("\n\nRERANKED RESULTS")
    print("=" * 70)

    for index, result in enumerate(
        final_results,
        start=1,
    ):

        print("\n" + "-" * 70)

        print(f"Rank           : {index}")
        print(f"Policy         : {result['policy_name']}")
        print(f"Chunk ID       : {result['chunk_id']}")
        print(
            f"Reranker score : "
            f"{result['reranker_score']:.4f}"
        )

        print("\nText:")
        print(result["text"])


if __name__ == "__main__":
    main()