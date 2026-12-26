from src.rag.hybrid_retriever import HybridPolicyRetriever

retriever = HybridPolicyRetriever()

results = retriever.search(
    query="Are pre-existing medical conditions covered?",
    top_k=10,
    policy_name="Health Secure Plus"
)

for result in results:
    print("\nPolicy:", result.get("policy_name"))
    print("Chunk:", result.get("chunk_id"))
    print("Content:", result.get("text"))