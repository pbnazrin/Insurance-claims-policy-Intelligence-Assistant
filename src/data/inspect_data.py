from pathlib import Path
import pandas as pd


DATA_DIR = Path("data/raw")


FILES = [
    "customers.csv",
    "policies.csv",
    "claims.csv",
    "claim_documents.csv",
    "hospitals.csv",
    "customer_interactions.csv",
    "evaluation_questions.csv",
]


def inspect_file(filename: str):
    path = DATA_DIR / filename

    df = pd.read_csv(path)

    print("\n" + "=" * 70)
    print(f"FILE: {filename}")
    print("=" * 70)

    print(f"Rows    : {len(df):,}")
    print(f"Columns : {len(df.columns)}")

    print("\nColumns:")
    print(df.columns.tolist())

    print("\nData types:")
    print(df.dtypes)

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nSample:")
    print(df.head(3))


def main():
    for filename in FILES:
        inspect_file(filename)


if __name__ == "__main__":
    main()
