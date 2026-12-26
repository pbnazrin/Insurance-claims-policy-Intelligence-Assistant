from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.rag.retriever import PolicyRetriever


class HybridPolicyRetriever:

    def __init__(self):
        self.semantic_retriever = PolicyRetriever()

        collection = self.semantic_retriever.collection

        stored = collection.get(
            include=["documents", "metadatas"]
        )

        self.documents = stored["documents"]
        self.metadatas = stored["metadatas"]
        self.ids = stored["ids"]

        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words="english",
        )

        self.tfidf_matrix = self.vectorizer.fit_transform(
            self.documents
        )

    def keyword_search(
        self,
        query: str,
        top_k: int = 5,
        policy_name: str | None = None,
    ) -> list[dict]:

        query_vector = self.vectorizer.transform([query])

        scores = cosine_similarity(
            query_vector,
            self.tfidf_matrix,
        )[0]

        candidate_indices = range(len(self.documents))

        if policy_name:
            candidate_indices = [
                index
                for index in candidate_indices
                if self.metadatas[index]["policy_name"]
                == policy_name
            ]

        ranked_indices = sorted(
            candidate_indices,
            key=lambda index: scores[index],
            reverse=True
            )[:top_k]

        results = []

        for rank, index in enumerate(ranked_indices, start=1):

            if scores[index] <= 0:
                continue

            metadata = self.metadatas[index]

            results.append(
                {
                    "chunk_id": self.ids[index],
                    "text": self.documents[index],
                    "policy_name": metadata["policy_name"],
                    "source": metadata["source"],
                    "chunk_index": metadata["chunk_index"],
                    "keyword_score": float(scores[index]),
                    "keyword_rank": rank,
                }
            )

        return results

    def semantic_search(
        self,
        query: str,
        top_k: int = 5,
        policy_name: str | None = None,
    ) -> list[dict]:

        results = self.semantic_retriever.search(
            query=query,
            top_k=top_k,
            policy_name=policy_name,
        )

        for rank, result in enumerate(results, start=1):
            result["semantic_rank"] = rank

        return results

    def reciprocal_rank_fusion(
        self,
        semantic_results: list[dict],
        keyword_results: list[dict],
        k: int = 60,
    ) -> list[dict]:

        fused = {}

        # Semantic rankings
        for result in semantic_results:

            chunk_id = result["chunk_id"]

            if chunk_id not in fused:
                fused[chunk_id] = {
                    **result,
                    "rrf_score": 0.0,
                }

            fused[chunk_id]["rrf_score"] += (
                1 / (k + result["semantic_rank"])
            )

        # Keyword rankings
        for result in keyword_results:

            chunk_id = result["chunk_id"]

            if chunk_id not in fused:
                fused[chunk_id] = {
                    **result,
                    "rrf_score": 0.0,
                }

            fused[chunk_id]["rrf_score"] += (
                1 / (k + result["keyword_rank"])
            )

        ranked_results = sorted(
            fused.values(),
            key=lambda x: x["rrf_score"],
            reverse=True,
        )

        return ranked_results

    def search(
        self,
        query: str,
        top_k: int = 5,
        policy_name: str | None = None,
    ) -> list[dict]:

        semantic_results = self.semantic_search(
            query=query,
            top_k=top_k,
            policy_name=policy_name
        )

        keyword_results = self.keyword_search(
            query=query,
            top_k=top_k,
            policy_name=policy_name
        )

        fused_results = self.reciprocal_rank_fusion(
            semantic_results=semantic_results,
            keyword_results=keyword_results,
        )

        return fused_results[:top_k]


if __name__ == "__main__":

    retriever = HybridPolicyRetriever()

    query = "What is the waiting period for maternity coverage?"

    results = retriever.search(
        query=query,
        top_k=5,
    )

    print("=" * 70)
    print("HYBRID RETRIEVAL")
    print("=" * 70)

    print(f"\nQuery: {query}")

    for index, result in enumerate(results, start=1):

        print("\n" + "-" * 70)

        print(f"Result          : {index}")
        print(f"Chunk ID        : {result['chunk_id']}")
        print(f"Policy          : {result['policy_name']}")
        print(f"Source          : {result['source']}")
        print(f"Chunk index     : {result['chunk_index']}")
        print(f"RRF score       : {result['rrf_score']:.6f}")

        if "semantic_rank" in result:
            print(f"Semantic rank   : {result['semantic_rank']}")

        if "keyword_rank" in result:
            print(f"Keyword rank    : {result['keyword_rank']}")

        print("\nText:")
        print(result["text"])