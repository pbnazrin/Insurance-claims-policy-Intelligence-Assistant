from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine


DATA_DIR = Path("data/raw")
DB_DIR = Path("database")
DB_DIR.mkdir(exist_ok=True)

DB_PATH = DB_DIR / "insurance.db"

engine = create_engine(f"sqlite:///{DB_PATH}")


FILES = {
    "customers": "customers.csv",
    "policies": "policies.csv",
    "claims": "claims.csv",
    "claim_documents": "claim_documents.csv",
    "hospitals": "hospitals.csv",
    "customer_interactions": "customer_interactions.csv",
}


def load_csv_to_database(table_name: str, filename: str):
    path = DATA_DIR / filename

    print(f"Loading {filename}...")

    df = pd.read_csv(path)

    df.to_sql(
        table_name,
        engine,
        if_exists="replace",
        index=False,
        chunksize=5000,
    )

    print(f"  Rows loaded: {len(df):,}")


def main():
    print("=" * 70)
    print("INSURANCE DATABASE LOADING")
    print("=" * 70)

    for table_name, filename in FILES.items():
        load_csv_to_database(table_name, filename)

    print("\nDatabase created successfully.")
    print(f"Location: {DB_PATH}")


if __name__ == "__main__":
    main()