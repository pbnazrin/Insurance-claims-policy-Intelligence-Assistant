from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.rag.ingestion import load_policy_documents


def create_policy_chunks() -> list[dict]:
    """
    Load policy documents and split them using
    RecursiveCharacterTextSplitter.
    """

    documents = load_policy_documents()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            "",
        ],
    )

    all_chunks = []

    for document in documents:

        chunks = splitter.split_text(document["text"])

        for index, chunk in enumerate(chunks):

            all_chunks.append(
                {
                    "chunk_id": f"{document['policy_name']}_{index}",
                    "policy_name": document["policy_name"],
                    "source": document["source"],
                    "chunk_index": index,
                    "text": chunk,
                }
            )

    return all_chunks


if __name__ == "__main__":

    chunks = create_policy_chunks()

    print("=" * 70)
    print("POLICY DOCUMENT CHUNKING")
    print("=" * 70)

    print(f"Total chunks: {len(chunks)}")

    for chunk in chunks[:5]:

        print("\n" + "-" * 70)

        print(f"Chunk ID    : {chunk['chunk_id']}")
        print(f"Policy      : {chunk['policy_name']}")
        print(f"Source      : {chunk['source']}")
        print(f"Chunk index : {chunk['chunk_index']}")
        print(f"Length      : {len(chunk['text'])}")

        print("\nText:")
        print(chunk["text"])