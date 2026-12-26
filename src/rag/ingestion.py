from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
POLICY_DIR = PROJECT_ROOT / "data" / "raw" / "policy_documents"


def load_policy_documents() -> list[dict]:

    documents = []

    for file_path in sorted(POLICY_DIR.glob("*.txt")):
        text = file_path.read_text(encoding="utf-8").strip()

        policy_name = file_path.stem.replace("_", " ")

        documents.append(
            {
                "policy_name": policy_name,
                "source": file_path.name,
                "text": text,
            }
        )

    return documents


if __name__ == "__main__":
    documents = load_policy_documents()

    print("=" * 70)
    print("POLICY DOCUMENT LOADER")
    print("=" * 70)

    print(f"Documents found: {len(documents)}")

    for document in documents:
        print("\n" + "-" * 70)
        print(f"Policy : {document['policy_name']}")
        print(f"Source : {document['source']}")
        print(f"Length : {len(document['text'])} characters")
        print("\nPreview:")
        print(document["text"][:300])