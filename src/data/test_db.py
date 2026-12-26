from sqlalchemy import create_engine, text


DB_PATH = "database/insurance.db"

engine = create_engine(f"sqlite:///{DB_PATH}")


def run_query(query: str):
    with engine.connect() as connection:
        result = connection.execute(text(query))

        for row in result:
            print(row)


def main():

    print("\n=== TABLES ===")

    run_query("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        ORDER BY name;
    """)

    print("\n=== CLAIM COUNT ===")

    run_query("""
        SELECT COUNT(*)
        FROM claims;
    """)

    print("\n=== POLICY COUNT ===")

    run_query("""
        SELECT COUNT(*)
        FROM policies;
    """)

    print("\n=== CLAIM + CUSTOMER ===")

    run_query("""
        SELECT
            c.claim_id,
            c.claim_status,
            c.claim_amount,
            cu.customer_name
        FROM claims c
        JOIN customers cu
            ON c.customer_id = cu.customer_id
        LIMIT 5;
    """)

    print("\n=== CLAIM + DOCUMENTS ===")

    run_query("""
        SELECT
            c.claim_id,
            cd.document_type,
            cd.upload_status,
            cd.verification_status
        FROM claims c
        JOIN claim_documents cd
            ON c.claim_id = cd.claim_id
        WHERE c.claim_id = 'CLM300000';
    """)
    
    print("\n=== CLAIM + HOSPITAL ===")

    run_query("""
        SELECT
            c.claim_id,
            c.hospital_id,
            h.hospital_name,
            h.network_status,
            h.specialty
        FROM claims c
        LEFT JOIN hospitals h
            ON c.hospital_id = h.hospital_id
        LIMIT 10;
    """)

if __name__ == "__main__":
    main()