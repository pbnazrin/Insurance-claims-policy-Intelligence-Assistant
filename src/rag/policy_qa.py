from src.agent.prompts import POLICY_SYSTEM_PROMPT
from src.llm.policy_llm import PolicyLLM
from src.rag.context_builder import build_policy_context
from src.rag.hybrid_retriever import HybridPolicyRetriever
from src.rag.reranker import PolicyReranker
from src.rag.citation_validator import validate_citations

ABSTENTION_MESSAGE = (
    "I couldn't find sufficient relevant information "
    "in the available policy documents to answer this "
    "question reliably. Please refer to the insurer "
    "for confirmation."
)

class PolicyQA:

    def __init__(self):
        self.retriever = HybridPolicyRetriever()
        self.reranker = PolicyReranker()
        self.llm = PolicyLLM()

    def answer(
        self,
        question: str,
        policy_name: str | None = None,
    ) -> dict:

        # 1. Retrieve candidate chunks
        candidates = self.retriever.search(
            query=question,
            top_k=5,
            policy_name=policy_name,
        )

        print("\n========== RETRIEVAL DEBUG ==========")
        for item in candidates:
            print("Policy:", item.get("policy_name"))
            print("Chunk:", item.get("chunk_id"))
            print("Text:", item.get("text"))


        # 2. Rerank candidates
        reranked_results = self.reranker.rerank(
            query=question,
            candidates=candidates,
            top_k=3,
        )

        print("\n========== RERANKER DEBUG ==========")
        for item in reranked_results:
            print("Policy:", item.get("policy_name"))
            print("Chunk:", item.get("chunk_id"))
            print("Score:", item.get("reranker_score"))
            print("Text:", item.get("text"))

        reranked_results = [
            result
            for result in reranked_results
            if result.get("text", "").strip()
        ]

        for result in reranked_results:
            print(
                f"Policy: {result['policy_name']} | "
                f"Chunk: {result['chunk_id']} | "
                f"Score: {result['reranker_score']:.4f}"
            )

        # 3. Abstain if no evidence was retrieved
        if not reranked_results:
            return {
                "question": question,
                "answer":ABSTENTION_MESSAGE,
                "sources": [],
                "status": "insufficient_evidence",
            }

        # 4. Build context
        context, sources = build_policy_context(reranked_results)

        print("\n========== CONTEXT DEBUG ==========")
        print(context)

        # 5. Construct prompt
        prompt = POLICY_SYSTEM_PROMPT.format(
            context=context,
            question=question,
        )

        print("\n========== FINAL PROMPT ==========")
        print(prompt)
        print("\n===== RETRIEVED CONTEXT =====")
        print(context)


        # 6. Generate answer
        answer = self.llm.generate(prompt)

        print("\n========== RAW LLM ANSWER ==========")
        print(repr(answer))

        # 7. Validate citation references.
        citation_result = validate_citations(
            answer=answer,
            sources=sources,
        )

        # 8. Abstain if citations are missing or invalid.
        if not citation_result["valid"]:
            return {
                "question": question,
                "answer": ABSTENTION_MESSAGE,
                "raw_answer": answer,  # Preserve original LLM response for debugging
                "sources": sources,    # Preserve retrieved chunks
                "status": "citation_validation_failed",
                "citation_validation": citation_result,
            }

        return {
            "question": question,
            "answer": answer,
            "sources": sources,
            "status": "answered",
            "citation_validation": citation_result,
        }