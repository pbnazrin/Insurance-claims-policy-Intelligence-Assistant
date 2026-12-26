
from pathlib import Path
import sqlite3
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "raw"
DB_DIR = PROJECT_ROOT / "database"
SCHEMA_PATH = DB_DIR / "schema.sql"
DB_PATH = DB_DIR / "insurance_constrained.db"

FILES = {
    "customers": "customers.csv",
    "hospitals": "hospitals.csv",
    "policies": "policies.csv",
    "claims": "claims.csv",
    "claim_documents": "claim_documents.csv",
    "customer_interactions": "customer_interactions.csv",
}

def create_database():
    DB_DIR.mkdir(exist_ok=True)

    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(f"Schema not found: {SCHEMA_PATH}")

    # Avoid accidentally overwriting an existing database.
    if DB_PATH.exists():
        raise FileExistsError(
            f"{DB_PATH.name} already exists. "
            "Rename or remove it before recreating."
        )

    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        # Create all tables and constraints first.
        schema = SCHEMA_PATH.read_text(encoding="utf-8")
        connection.executescript(schema)

        # Load data in parent-to-child order.
        for table_name, filename in FILES.items():
            csv_path = DATA_DIR / filename

            if not csv_path.exists():
                raise FileNotFoundError(
                    f"CSV file not found: {csv_path}"
                )

            print(f"Loading {table_name}...")

            df = pd.read_csv(csv_path)

            df.to_sql(
                table_name,
                connection,
                if_exists="append",
                index=False,
                chunksize=5000,
            )

            print(f"  Loaded {len(df):,} rows")

        connection.commit()

        # Validate foreign keys.
        violations = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if violations:
            raise ValueError(
                f"Foreign key violations: {violations[:10]}"
            )

        # Validate database integrity.
        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        if integrity != "ok":
            raise ValueError(
                f"Database integrity check failed: {integrity}"
            )

        print("\nDatabase created successfully!")
        print(f"Location: {DB_PATH}")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    create_database()
