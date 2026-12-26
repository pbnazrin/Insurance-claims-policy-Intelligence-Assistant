
from sqlalchemy import text
from src.data.db import get_engine


def get_claim_documents(claim_id: str) -> dict:
    """Get all documents associated with a claim."""

    query = text("""
        SELECT
            claim_id,
            document_type,
            upload_status,
            verification_status,
            file_type
        FROM claim_documents
        WHERE claim_id = :claim_id
        ORDER BY document_type
    """)

    with get_engine().connect() as connection:
        rows = connection.execute(
            query, {"claim_id": claim_id}
        ).mappings().all()

    if not rows:
        return {
            "found": False,
            "claim_id": claim_id,
            "documents": []
        }

    documents = [dict(row) for row in rows]

    return {
        "found": True,
        "claim_id": claim_id,
        "document_count": len(documents),
        "documents": documents
    }


def analyze_claim_documents(claim_id: str) -> dict:
    """Categorise claim documents by upload and verification status."""

    result = get_claim_documents(claim_id)

    if not result["found"]:
        return result

    missing = []
    pending = []
    rejected = []
    verified = []
    unclassified = []

    for document in result["documents"]:
        upload_status = str(
            document["upload_status"] or ""
        ).strip().lower()

        verification_status = str(
            document["verification_status"] or ""
        ).strip().lower()

        if upload_status == "missing":
            missing.append(document)

        elif verification_status == "pending":
            pending.append(document)

        elif verification_status == "rejected":
            rejected.append(document)

        elif verification_status == "verified":
            verified.append(document)

        else:
            unclassified.append(document)

    return {
        "found": True,
        "claim_id": claim_id,
        "total_documents": result["document_count"],
        "missing_documents": missing,
        "pending_documents": pending,
        "rejected_documents": rejected,
        "verified_documents": verified,
        "unclassified_documents": unclassified,
    }
