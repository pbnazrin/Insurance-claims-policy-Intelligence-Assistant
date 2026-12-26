from sqlalchemy import text
from src.data.db import get_engine

def get_policy_status(policy_id:str)->dict:
   query = text("""
        SELECT
            policy_id,
            customer_id,
            product_name,
            policy_status,
            policy_start_date,
            policy_end_date
        FROM policies
        WHERE policy_id = :policy_id
    """)
   
   with get_engine().connect() as conn:
        result = conn.execute(query,{"policy_id":policy_id}).mappings().first()
   if not result:
        return {
            "found": False,
            "message": f"No policy found with ID {policy_id}"
        }

   return {
        "found": True,
        **dict(result)
    }

def get_policy_details(policy_id: str) -> dict:
    query = text("""
        SELECT *
        FROM policies
        WHERE policy_id = :policy_id
    """)

    with get_engine().connect() as conn:
        result = conn.execute(
            query,
            {"policy_id": policy_id}
        ).mappings().first()

    if not result:
        return {
            "found": False,
            "message": f"No policy found with ID {policy_id}"
        }

    return {
        "found": True,
        **dict(result)
    }