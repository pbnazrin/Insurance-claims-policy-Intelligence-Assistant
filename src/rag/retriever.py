from src.rag.embeddings import PolicyEmbeddingModel
from src.rag.vector_store import PolicyVectorStore


class PolicyRetriever:

    def __init__(self):
        self.vector_store = PolicyVectorStore()
        self.embedding_model = self.vector_store.embedding_model
        self.collection = self.vector_store.collection

    def search(
        self,
        query: str,
        top_k: int = 5,
        policy_name: str | None = None,
    ) -> list[dict]:
        """
        Search policy chunks using semantic similarity.

        Args:
            query: User's policy-related question.
            top_k: Number of chunks to retrieve.
            policy_name: Optional policy metadata filter.

        Returns:
            Ranked list of relevant chunks.
        """

        query_embedding = self.embedding_model.embed_query(query)

        query_params = {
            "query_embeddings": [query_embedding],
            "n_results": top_k,
        }

        # Apply metadata filtering when a policy is known.
        if policy_name:
            query_params["where"] = {
                "policy_name": policy_name
            }

        results = self.collection.query(**query_params)

        retrieved_chunks = []

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]
        ids = results.get("ids", [[]])[0]

        for chunk_id, document, metadata, distance in zip(
            ids,
            documents,
            metadatas,
            distances,
        ):
            retrieved_chunks.append(
                {
                    "chunk_id": chunk_id,
                    "text": document,
                    "policy_name": metadata.get("policy_name"),
                    "source": metadata.get("source"),
                    "chunk_index": metadata.get("chunk_index"),
                    "distance": distance,
                }
            )

        return retrieved_chunks


if __name__ == "__main__":

    retriever = PolicyRetriever()

    query = "Does Health Secure Plus cover maternity?"

    results = retriever.search(
        query=query,
        top_k=5,
        policy_name="Health Secure Plus",
    )

    print("=" * 70)
    print("POLICY RETRIEVAL TEST")
    print("=" * 70)

    print(f"\nQuery: {query}")

    for index, result in enumerate(results, start=1):

        print("\n" + "-" * 70)

        print(f"Result       : {index}")
        print(f"Chunk ID     : {result['chunk_id']}")
        print(f"Policy       : {result['policy_name']}")
        print(f"Source       : {result['source']}")
        print(f"Chunk index  : {result['chunk_index']}")
        print(f"Distance     : {result['distance']}")

        print("\nText:")
        print(result["text"])