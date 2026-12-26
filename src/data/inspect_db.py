from src.data.db import get_engine
import pandas as pd

engine = get_engine()

# Get all table names
tables = pd.read_sql(
    "SELECT name FROM sqlite_master WHERE type='table'",
    engine
)

print("DATABASE TABLES:")
print(tables["name"].tolist())

# Inspect each table
for table in tables["name"]:
    print(f"\n{'=' * 60}")
    print(f"TABLE: {table}")
    print("=" * 60)

    schema = pd.read_sql(
        f'PRAGMA table_info("{table}")',
        engine
    )

    print(schema[["name", "type", "pk"]].to_string(index=False))