import json
import re

from src.llm.policy_llm import PolicyLLM

INTENT_PROMPT = """
You are an intent classifier for an enterprise insurance assistant.

Classify the user's question into exactly ONE of these intents:

1. claim_status
   Questions about the current progress or status of a claim.

2. claim_details
   Questions about structured claim information such as
   claim amount, customer, hospital, diagnosis or claim date.

3. document_analysis
   Questions about claim documents, upload status or verification.

4. policy_status
   Questions asking whether a specific policy is active,
   expired, cancelled or valid.

5. policy_details
   Questions requesting structured policy record information,
   such as premium, sum insured, start date or end date.
   Usually requires a policy ID.

6. policy_qa
   Questions about insurance concepts and policy document content:
   coverage, exclusions, benefits, waiting periods,
   pre-existing diseases, maternity, conditions and policy rules.

   IMPORTANT: These questions do NOT require a policy ID.
   If the user asks about a waiting period or coverage condition,
   ALWAYS classify it as policy_qa, even if no policy name or ID
   is provided.

7. claim_and_policy_analysis
   Questions explicitly asking to assess a specific claim
   against applicable policy coverage or conditions.

8. general
   Greetings or questions unrelated to supported operations.

Classification rules:
- "What is the pre-existing disease waiting period?" -> policy_qa
- "What is the maternity waiting period?" -> policy_qa
- "Are pre-existing conditions covered?" -> policy_qa
- "Is maternity covered under Critical Care Elite?" -> policy_qa
- "What is the premium for policy POL123456?" -> policy_details
- "What is the status of policy POL123456?" -> policy_status
- "What is the status of claim CLM123456?" -> claim_status
- "Are all documents for claim CLM123456 verified?" -> document_analysis
- "Assess whether claim CLM123456 is covered under its policy." -> claim_and_policy_analysis

Do not classify a question as policy_details just because
it mentions a policy-related term.

Never invent claim IDs or policy names.
Return ONLY valid JSON.

Expected JSON:
{{
    "intent": "one of the allowed intents",
    "claim_id": null,
    "policy_name": null
}}

User question:
{question}
"""

class IntentClassifier:

    def __init__(self):
        self.llm=PolicyLLM()

    def classify(self, question:str)->dict:
        prompt = INTENT_PROMPT.format(question=question)

        response = self.llm.generate(prompt)

        try:
            # Extract JSON if the model includes extra text
            match = re.search(
                r"\{.*\}",
                response,
                re.DOTALL
            )

            if not match:
                raise ValueError("No JSON found")

            result = json.loads(match.group())

            allowed_intents = {
                "claim_status",
                "claim_details",
                "document_analysis",
                "policy_status",
                "policy_details",
                "policy_qa",
                "claim_and_policy_analysis",
                "general",
            }

            if result.get("intent") not in allowed_intents:
                raise ValueError("Invalid intent")

            #Extract polic ID
            policy_match = re.search(
                r"\bPOL\d+\b",
                question,
                re.IGNORECASE
            )

            result["policy_id"] = (
                policy_match.group().upper()
                if policy_match else None
            )


            # Extract claim ID deterministically.
            # Do not rely on the LLM to copy identifiers perfectly.
            claim_match = re.search(
                r"\bCLM\d+\b",
                question,
                re.IGNORECASE
            )

            if claim_match:
                result["claim_id"] = claim_match.group().upper()
            else:
                result["claim_id"] = None

            return result

        except (ValueError, json.JSONDecodeError):
            return {
                "intent": "general",
                "claim_id": None,
                "policy_id": None,
                "policy_name": None,
            }