# from src.data.db import get_engine
# import pandas as pd

# engine = get_engine()

# candidate_keys = {
#     "customers": "customer_id",
#     "policies": "policy_id",
#     "claims": "claim_id",
#     "hospitals": "hospital_id",
#     "customer_interactions": "interaction_id",
# }

# for table, column in candidate_keys.items():

#     query = f"""
#         SELECT
#             COUNT(*) AS total_rows,
#             COUNT({column}) AS non_null_ids,
#             COUNT(DISTINCT {column}) AS unique_ids
#         FROM {table}
#     """

#     result = pd.read_sql(query, engine)

#     print(f"\n{table.upper()}")
#     print(result.to_string(index=False))

    # Validate relationships

# from src.data.db import get_engine
# import pandas as pd

# engine = get_engine()

# relationships = [
#     ("policies", "customer_id", "customers", "customer_id"),
#     ("claims", "hospital_id", "hospitals", "hospital_id"),
#     ("claim_documents", "claim_id", "claims", "claim_id"),
#     ("customer_interactions", "customer_id", "customers", "customer_id"),
#     ("customer_interactions", "claim_id", "claims", "claim_id"),
# ]

# for child_table, child_col, parent_table, parent_col in relationships:

#     query = f"""
#         SELECT
#             COUNT(*) AS total_rows,
#             SUM(CASE WHEN child.{child_col} IS NOT NULL THEN 1 ELSE 0 END)
#                 AS non_null_values,
#             SUM(
#                 CASE
#                     WHEN child.{child_col} IS NOT NULL
#                     AND parent.{parent_col} IS NULL
#                     THEN 1
#                     ELSE 0
#                 END
#             ) AS unmatched_values
#         FROM {child_table} child
#         LEFT JOIN {parent_table} parent
#             ON child.{child_col} = parent.{parent_col}
#     """

#     result = pd.read_sql(query, engine)

#     print(f"\n{child_table}.{child_col} -> {parent_table}.{parent_col}")
#     print(result.to_string(index=False))


# Check Document Keys
# from src.data.db import get_engine
# import pandas as pd

# engine = get_engine()

# query = """
# SELECT
#     COUNT(*) AS total_rows,
#     COUNT(DISTINCT claim_id || '|' || document_type)
#         AS unique_combinations,
#     COUNT(*) - COUNT(DISTINCT claim_id || '|' || document_type)
#         AS duplicate_combinations
# FROM claim_documents
# """

# result = pd.read_sql(query, engine)

# print(result.to_string(index=False))

# print("\nSample duplicate combinations:")

# duplicates = pd.read_sql("""
#     SELECT
#         claim_id,
#         document_type,
#         COUNT(*) AS occurrences
#     FROM claim_documents
#     GROUP BY claim_id, document_type
#     HAVING COUNT(*) > 1
#     LIMIT 10
# """, engine)

# print(duplicates.to_string(index=False))

import pandas as pd
from sqlalchemy import text
from src.data.db import get_engine

engine = get_engine()

checks = {
    "claims.customer_id -> customers.customer_id": """
        SELECT COUNT(*)
        FROM claims c
        LEFT JOIN customers cu
            ON c.customer_id = cu.customer_id
        WHERE c.customer_id IS NOT NULL
          AND cu.customer_id IS NULL
    """,

    "claims.policy_id -> policies.policy_id": """
        SELECT COUNT(*)
        FROM claims c
        LEFT JOIN policies p
            ON c.policy_id = p.policy_id
        WHERE c.policy_id IS NOT NULL
          AND p.policy_id IS NULL
    """
}

with engine.connect() as connection:
    for relationship, query in checks.items():
        unmatched = connection.execute(text(query)).scalar()
        print(f"{relationship}: {unmatched} unmatched records")