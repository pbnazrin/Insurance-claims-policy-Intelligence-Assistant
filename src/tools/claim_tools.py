
from sqlalchemy import text
from src.data.db import get_engine


def get_claim_status(claim_id: str) -> dict:
    """Get the current status of an insurance claim."""

    query = text("""
        SELECT
            claim_id,
            claim_status,
            claim_amount,
            approved_amount,
            manual_review_flag,
            rejection_or_adjustment_reason
        FROM claims
        WHERE claim_id = :claim_id
    """)

    with get_engine().connect() as connection:
        result = connection.execute(
            query, {"claim_id": claim_id}
        ).mappings().first()

    if result is None:
        return {
            "found": False,
            "claim_id": claim_id,
            "message": f"Claim {claim_id} was not found."
        }

    return {"found": True, **dict(result)}


def get_claim_details(claim_id: str) -> dict:
    """Get claim details along with customer, policy and hospital information."""

    query = text("""
        SELECT
            c.claim_id,
            c.claim_status,
            c.claim_amount,
            c.approved_amount,
            c.claim_date,
            c.diagnosis_or_loss_type,
            c.manual_review_flag,
            c.fraud_risk_score,
            c.rejection_or_adjustment_reason,

            cu.customer_id,
            cu.customer_name,

            p.policy_id,
            p.product_name,
            p.policy_status,
            p.sum_insured,

            h.hospital_id,
            h.hospital_name,
            h.network_status AS hospital_network_status

        FROM claims c
        LEFT JOIN customers cu
            ON c.customer_id = cu.customer_id
        LEFT JOIN policies p
            ON c.policy_id = p.policy_id
        LEFT JOIN hospitals h
            ON c.hospital_id = h.hospital_id

        WHERE c.claim_id = :claim_id
    """)

    with get_engine().connect() as connection:
        result = connection.execute(
            query, {"claim_id": claim_id}
        ).mappings().first()

    if result is None:
        return {
            "found": False,
            "claim_id": claim_id,
            "message": f"Claim {claim_id} was not found."
        }

    return {"found": True, **dict(result)}
