
from pathlib import Path
import json
import re

import pandas as pd

from src.rag.hybrid_retriever import HybridPolicyRetriever
from src.rag.reranker import PolicyReranker


# ==========================================================
# 1. PROJECT PATHS AND CONFIGURATION
# ==========================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

EVALUATION_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "evaluation_questions.csv"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "retrieval_evaluation.csv"
)

EVAL_COLUMNS = [
    "evaluation_id",
    "product_name",
    "question",
    "expected_answer",
    "category",
]


# ==========================================================
# 2. LOAD EVALUATION DATASET
# ==========================================================

def load_evaluation_questions() -> pd.DataFrame:
    """
    Load the evaluation questions from CSV.
    """

    df = pd.read_csv(
        EVALUATION_FILE,
        header=None,
        names=EVAL_COLUMNS,
    )

    # Remove the first row if it contains column names.
    if (
        not df.empty
        and str(df.iloc[0]["evaluation_id"]).strip().lower()
        == "evaluation_id"
    ):
        df = df.iloc[1:].reset_index(drop=True)

    # Remove rows without essential evaluation fields.
    df = df.dropna(
        subset=[
            "evaluation_id",
            "product_name",
            "question",
            "expected_answer",
        ]
    )

    return df


# ==========================================================
# 3. TEXT NORMALIZATION
# ==========================================================

def normalize_text(text: str) -> str:
    """
    Convert text into a consistent format
    for comparison.
    """

    text = str(text).lower()

    text = re.sub(
        r"[^a-z0-9\s]",
        " ",
        text,
    )

    text = re.sub(
        r"\s+",
        " ",
        text,
    )

    return text.strip()


def tokenize(text: str) -> set[str]:
    """
    Convert normalized text into unique tokens.
    """

    normalized = normalize_text(text)

    return {
        token
        for token in normalized.split()
        if len(token) > 2
    }


# ==========================================================
# 4. POLICY MATCHING
# ==========================================================

def policy_match(
    expected_policy: str,
    results: list[dict],
) -> bool:
    """
    Check whether the expected policy appears
    in the retrieved results.
    """

    expected = normalize_text(expected_policy)

    for result in results:

        retrieved_policy = normalize_text(
            result.get("policy_name", "")
        )

        if expected == retrieved_policy:
            return True

    return False


# ==========================================================
# 5. ANSWER KEYWORD COVERAGE
# ==========================================================

def answer_keyword_coverage(
    expected_answer: str,
    results: list[dict],
) -> float:
    """
    Calculate the percentage of expected-answer
    keywords present in the retrieved context.

    This is a diagnostic proxy, not a semantic
    correctness or faithfulness metric.
    """

    expected_tokens = tokenize(expected_answer)

    if not expected_tokens:
        return 0.0

    retrieved_text = " ".join(
        str(result.get("text", ""))
        for result in results
    )

    retrieved_tokens = tokenize(retrieved_text)

    matched_tokens = expected_tokens.intersection(
        retrieved_tokens
    )

    return len(matched_tokens) / len(expected_tokens)


# ==========================================================
# 6. FORMAT RETRIEVED CHUNKS
# ==========================================================

def format_retrieved_chunks(
    results: list[dict],
) -> str:
    """
    Convert retrieved chunk information into JSON
    so it can be stored in the evaluation CSV.
    """

    chunks = []

    for result in results:

        chunks.append({
            "policy_name": result.get("policy_name"),
            "chunk_id": result.get("chunk_id"),
            "source": result.get("source"),
            "reranker_score": result.get("reranker_score"),
            "text": result.get("text"),
        })

    return json.dumps(
        chunks,
        ensure_ascii=False,
    )


# ==========================================================
# 7. EVALUATE ONE QUESTION
# ==========================================================

def evaluate_question(
    question_row: pd.Series,
    hybrid_retriever: HybridPolicyRetriever,
    reranker: PolicyReranker,
) -> dict:

    question = question_row["question"]
    product_name = question_row["product_name"]
    expected_answer = question_row["expected_answer"]

    # ------------------------------------------------------
    # STEP 1: HYBRID RETRIEVAL
    # ------------------------------------------------------

    hybrid_results = hybrid_retriever.search(
        query=question,
        top_k=5,
    )

    # ------------------------------------------------------
    # STEP 2: RERANKING
    # ------------------------------------------------------

    reranked_results = reranker.rerank(
        query=question,
        candidates=hybrid_results,
        top_k=3,
    )

    # ------------------------------------------------------
    # STEP 3: POLICY-FILTERED RETRIEVAL
    # ------------------------------------------------------

    filtered_results = hybrid_retriever.search(
        query=question,
        top_k=5,
        policy_name=product_name,
    )

    # ------------------------------------------------------
    # STEP 4: POLICY MATCH METRICS
    # ------------------------------------------------------

    hybrid_policy_hit = policy_match(
        product_name,
        hybrid_results,
    )

    reranked_policy_hit = policy_match(
        product_name,
        reranked_results,
    )

    filtered_policy_hit = policy_match(
        product_name,
        filtered_results,
    )

    # ------------------------------------------------------
    # STEP 5: ANSWER KEYWORD COVERAGE
    # ------------------------------------------------------

    hybrid_answer_coverage = answer_keyword_coverage(
        expected_answer,
        hybrid_results,
    )

    reranked_answer_coverage = answer_keyword_coverage(
        expected_answer,
        reranked_results,
    )

    filtered_answer_coverage = answer_keyword_coverage(
        expected_answer,
        filtered_results,
    )

    # ------------------------------------------------------
    # STEP 6: PRINT QUESTION-LEVEL DEBUG INFORMATION
    # ------------------------------------------------------

    print("\n" + "=" * 70)
    print(f"Evaluation ID: {question_row['evaluation_id']}")
    print(f"Question: {question}")
    print(f"Expected policy: {product_name}")

    print("\nHYBRID RETRIEVAL")

    for rank, result in enumerate(
        hybrid_results,
        start=1,
    ):
        print(
            f"Rank {rank} | "
            f"{result.get('policy_name')} | "
            f"{result.get('chunk_id')}"
        )

    print("\nRERANKED RESULTS")

    for rank, result in enumerate(
        reranked_results,
        start=1,
    ):
        print(
            f"Rank {rank} | "
            f"{result.get('policy_name')} | "
            f"{result.get('chunk_id')} | "
            f"Score: {result.get('reranker_score')}"
        )

    print("\nPOLICY-FILTERED RESULTS")

    for rank, result in enumerate(
        filtered_results,
        start=1,
    ):
        print(
            f"Rank {rank} | "
            f"{result.get('policy_name')} | "
            f"{result.get('chunk_id')}"
        )

    # ------------------------------------------------------
    # STEP 7: RETURN EVALUATION RESULTS
    # ------------------------------------------------------

    return {
        "evaluation_id": question_row["evaluation_id"],
        "category": question_row["category"],
        "product_name": product_name,
        "question": question,
        "expected_answer": expected_answer,

        # Policy matching
        "hybrid_policy_hit": hybrid_policy_hit,
        "reranked_policy_hit": reranked_policy_hit,
        "filtered_policy_hit": filtered_policy_hit,

        # Keyword coverage
        "hybrid_answer_coverage": round(
            hybrid_answer_coverage,
            4,
        ),

        "reranked_answer_coverage": round(
            reranked_answer_coverage,
            4,
        ),

        "filtered_answer_coverage": round(
            filtered_answer_coverage,
            4,
        ),

        # Top retrieved policies
        "hybrid_top_policy": (
            hybrid_results[0].get("policy_name")
            if hybrid_results
            else None
        ),

        "reranked_top_policy": (
            reranked_results[0].get("policy_name")
            if reranked_results
            else None
        ),

        "filtered_top_policy": (
            filtered_results[0].get("policy_name")
            if filtered_results
            else None
        ),

        # Top chunk IDs
        "hybrid_top_chunk": (
            hybrid_results[0].get("chunk_id")
            if hybrid_results
            else None
        ),

        "reranked_top_chunk": (
            reranked_results[0].get("chunk_id")
            if reranked_results
            else None
        ),

        "filtered_top_chunk": (
            filtered_results[0].get("chunk_id")
            if filtered_results
            else None
        ),

        # Full retrieved chunk details
        "hybrid_chunks": format_retrieved_chunks(
            hybrid_results
        ),

        "reranked_chunks": format_retrieved_chunks(
            reranked_results
        ),

        "filtered_chunks": format_retrieved_chunks(
            filtered_results
        ),
    }


# ==========================================================
# 8. PRINT EVALUATION SUMMARY
# ==========================================================

def print_summary(
    results_df: pd.DataFrame,
) -> None:

    print("\n")
    print("=" * 70)
    print("RETRIEVAL EVALUATION SUMMARY")
    print("=" * 70)

    total = len(results_df)

    if total == 0:
        print("No evaluation questions found.")
        return

    hybrid_policy_accuracy = (
        results_df["hybrid_policy_hit"].mean()
    )

    reranked_policy_accuracy = (
        results_df["reranked_policy_hit"].mean()
    )

    filtered_policy_accuracy = (
        results_df["filtered_policy_hit"].mean()
    )

    hybrid_coverage = (
        results_df["hybrid_answer_coverage"].mean()
    )

    reranked_coverage = (
        results_df["reranked_answer_coverage"].mean()
    )

    filtered_coverage = (
        results_df["filtered_answer_coverage"].mean()
    )

    print(f"\nEvaluation questions: {total}")

    print("\nPOLICY MATCH RATE")

    print(
        f"Hybrid retrieval       : "
        f"{hybrid_policy_accuracy:.2%}"
    )

    print(
        f"Reranked retrieval     : "
        f"{reranked_policy_accuracy:.2%}"
    )

    print(
        f"Policy-filtered search : "
        f"{filtered_policy_accuracy:.2%}"
    )

    print("\nANSWER KEYWORD COVERAGE")

    print(
        f"Hybrid retrieval       : "
        f"{hybrid_coverage:.2%}"
    )

    print(
        f"Reranked retrieval     : "
        f"{reranked_coverage:.2%}"
    )

    print(
        f"Policy-filtered search : "
        f"{filtered_coverage:.2%}"
    )

    print("\nQUESTION-LEVEL RESULTS")

    for _, row in results_df.iterrows():

        print("\n" + "-" * 70)

        print(f"ID: {row['evaluation_id']}")
        print(f"Question: {row['question']}")

        print(
            f"Hybrid: {row['hybrid_top_policy']} "
            f"| Policy hit: {row['hybrid_policy_hit']}"
        )

        print(
            f"Reranked: {row['reranked_top_policy']} "
            f"| Policy hit: {row['reranked_policy_hit']}"
        )

        print(
            f"Filtered: {row['filtered_top_policy']} "
            f"| Policy hit: {row['filtered_policy_hit']}"
        )

        print(
            f"Coverage: "
            f"Hybrid={row['hybrid_answer_coverage']:.2%}, "
            f"Reranked={row['reranked_answer_coverage']:.2%}, "
            f"Filtered={row['filtered_answer_coverage']:.2%}"
        )


# ==========================================================
# 9. MAIN EXECUTION
# ==========================================================

def main():

    print("=" * 70)
    print("INSURANCE RAG RETRIEVAL EVALUATION")
    print("=" * 70)

    # Load evaluation questions.
    evaluation_df = load_evaluation_questions()



    print(
        f"\nEvaluation questions loaded: "
        f"{len(evaluation_df),evaluation_df}"
    )

    # Initialize retrieval components once.
    print("\nInitializing hybrid retriever...")

    hybrid_retriever = HybridPolicyRetriever()

    print("\nInitializing reranker...")

    reranker = PolicyReranker()

    # Evaluate every question.
    evaluation_results = []

    for _, row in evaluation_df.iterrows():

        print(
            f"\nEvaluating {row['evaluation_id']}..."
        )

        result = evaluate_question(
            question_row=row,
            hybrid_retriever=hybrid_retriever,
            reranker=reranker,
        )

        evaluation_results.append(result)

    # Convert results into a DataFrame.
    results_df = pd.DataFrame(
        evaluation_results
    )

    # Create output directory if needed.
    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Save evaluation results.
    results_df.to_csv(
        OUTPUT_FILE,
        index=False,
    )

    # Display summary.
    print_summary(results_df)

    print("\n")
    print("=" * 70)
    print("EVALUATION COMPLETED")
    print("=" * 70)

    print(f"\nResults saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
