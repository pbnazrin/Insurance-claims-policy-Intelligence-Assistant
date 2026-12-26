
from sqlalchemy import text
from src.data.db import get_engine


def get_hospital_details(hospital_id: str) -> dict:
    """Get hospital information using its ID."""

    query = text("""
        SELECT
            hospital_id,
            hospital_name,
            city,
            network_status,
            specialty
        FROM hospitals
        WHERE hospital_id = :hospital_id
    """)

    with get_engine().connect() as connection:
        result = connection.execute(
            query, {"hospital_id": hospital_id}
        ).mappings().first()

    if result is None:
        return {
            "found": False,
            "hospital_id": hospital_id,
            "message": f"Hospital {hospital_id} was not found."
        }

    return {"found": True, **dict(result)}
