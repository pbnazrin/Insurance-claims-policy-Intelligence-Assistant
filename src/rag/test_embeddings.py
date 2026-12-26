from src.rag.chunking import create_policy_chunks
from src.rag.embeddings import PolicyEmbeddingModel


def main():

    chunks = create_policy_chunks()

    embedding_model = PolicyEmbeddingModel()

    texts = [chunk["text"] for chunk in chunks[:5]]

    embeddings = embedding_model.embed_documents(texts)

    print("=" * 70)
    print("EMBEDDING TEST")
    print("=" * 70)

    print(f"Number of chunks embedded: {len(embeddings)}")

    if embeddings:
        print(f"Embedding dimension: {len(embeddings[0])}")

        print("\nFirst embedding:")
        print(embeddings[0][:10])


if __name__ == "__main__":
    main()