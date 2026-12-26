
PRAGMA foreign_keys = ON;

-- 1. Customers
CREATE TABLE customers (
    customer_id TEXT PRIMARY KEY,
    customer_name TEXT,
    age BIGINT,
    gender TEXT,
    city TEXT,
    state TEXT,
    customer_since TEXT,
    kyc_status TEXT,
    risk_segment TEXT
);

-- 2. Policies
CREATE TABLE policies (
    policy_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    policy_type TEXT,
    product_name TEXT,
    policy_start_date TEXT,
    policy_end_date TEXT,
    sum_insured BIGINT,
    annual_premium BIGINT,
    policy_status TEXT,
    co_pay_pct BIGINT,
    deductible BIGINT,
    waiting_period_days BIGINT,

    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id)
);

-- 3. Hospitals
CREATE TABLE hospitals (
    hospital_id TEXT PRIMARY KEY,
    hospital_name TEXT,
    city TEXT,
    network_status TEXT,
    specialty TEXT
);

-- 4. Claims
CREATE TABLE claims (
    claim_id TEXT PRIMARY KEY,
    customer_id TEXT,
    policy_id TEXT,
    policy_type TEXT,
    claim_date TEXT,
    claim_amount BIGINT,
    claim_status TEXT,
    approved_amount BIGINT,
    diagnosis_or_loss_type TEXT,
    hospital_id TEXT,
    fraud_risk_score FLOAT,
    manual_review_flag BIGINT,
    rejection_or_adjustment_reason TEXT,

    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id),

    FOREIGN KEY (policy_id)
        REFERENCES policies(policy_id),

    FOREIGN KEY (hospital_id)
        REFERENCES hospitals(hospital_id)
);

-- 5. Claim Documents
CREATE TABLE claim_documents (
    claim_id TEXT NOT NULL,
    document_type TEXT NOT NULL,
    upload_status TEXT,
    verification_status TEXT,
    file_type TEXT,

    PRIMARY KEY (claim_id, document_type),

    FOREIGN KEY (claim_id)
        REFERENCES claims(claim_id)
);

-- 6. Customer Interactions
CREATE TABLE customer_interactions (
    interaction_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    claim_id TEXT NOT NULL,
    interaction_date TEXT,
    channel TEXT,
    intent TEXT,
    sentiment TEXT,
    resolution_status TEXT,

    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id),

    FOREIGN KEY (claim_id)
        REFERENCES claims(claim_id)
);

-- Indexes for commonly queried relationships
CREATE INDEX idx_policies_customer
    ON policies(customer_id);

CREATE INDEX idx_claims_customer
    ON claims(customer_id);

CREATE INDEX idx_claims_policy
    ON claims(policy_id);

CREATE INDEX idx_claims_hospital
    ON claims(hospital_id);

CREATE INDEX idx_documents_claim
    ON claim_documents(claim_id);

CREATE INDEX idx_interactions_customer
    ON customer_interactions(customer_id);

CREATE INDEX idx_interactions_claim
    ON customer_interactions(claim_id);
