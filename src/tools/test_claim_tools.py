
from src.tools.claim_tools import (
    get_claim_status,
    get_claim_details,
)
from src.tools.document_tools import (
    get_claim_documents,
    analyze_claim_documents,
)
from src.tools.hospital_tools import get_hospital_details


CLAIM_ID = "CLM300500"

print("\n========== CLAIM STATUS ==========")
print(get_claim_status(CLAIM_ID))

print("\n========== CLAIM DETAILS ==========")
print(get_claim_details(CLAIM_ID))

print("\n========== CLAIM DOCUMENTS ==========")
print(get_claim_documents(CLAIM_ID))

print("\n========== DOCUMENT ANALYSIS ==========")
print(analyze_claim_documents(CLAIM_ID))

# Test hospital lookup separately after retrieving
# the claim's hospital_id.
claim = get_claim_details(CLAIM_ID)

if claim["found"] and claim["hospital_id"]:
    print("\n========== HOSPITAL DETAILS ==========")
    print(get_hospital_details(claim["hospital_id"]))
