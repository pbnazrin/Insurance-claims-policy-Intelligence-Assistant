from pathlib import Path

import chromadb

from src.rag.chunking import create_policy_chunks
from src.rag.embeddings import PolicyEmbeddingModel


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CHROMA_DIR = PROJECT_ROOT / "data" / "processed" / "chroma"

COLLECTION_NAME = "insurance_policies"


class PolicyVectorStore:

    def __init__(self):
        CHROMA_DIR.mkdir(parents=True, exist_ok=True)

        self.client = chromadb.PersistentClient(
            path=str(CHROMA_DIR)
        )

        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={
                "description": "Insurance policy document chunks"
            },
        )

        self.embedding_model = PolicyEmbeddingModel()

    def index_documents(self):
        """
        Create embeddings for all policy chunks and
        store them in Chroma.
        """

        chunks = create_policy_chunks()

        if not chunks:
            raise ValueError("No policy chunks found.")

        texts = [chunk["text"] for chunk in chunks]

        embeddings = self.embedding_model.embed_documents(texts)

        ids = [
            chunk["chunk_id"]
            for chunk in chunks
        ]

        metadatas = [
            {
                "policy_name": chunk["policy_name"],
                "source": chunk["source"],
                "chunk_index": chunk["chunk_index"],
            }
            for chunk in chunks
        ]

        self.collection.upsert(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas,
        )

        print("=" * 70)
        print("VECTOR STORE INDEXING")
        print("=" * 70)

        print(f"Chunks indexed: {len(chunks)}")
        print(f"Collection     : {COLLECTION_NAME}")
        print(f"Vector store   : {CHROMA_DIR}")

    def count(self) -> int:
        """
        Return the number of stored chunks.
        """

        return self.collection.count()


if __name__ == "__main__":

    vector_store = PolicyVectorStore()

    vector_store.index_documents()

    print("\nStored vectors:", vector_store.count())