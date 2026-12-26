import re


MAX_QUESTION_LENGTH = 2000


def validate_question(question: str) -> tuple[bool, str | None]:

    if not isinstance(question, str):
        return False, "Please enter a valid question."

    question = question.strip()

    if not question:
        return False, "Please enter a question."

    if len(question) > MAX_QUESTION_LENGTH:
        return (
            False,
            f"Your question is too long. Please keep it under "
            f"{MAX_QUESTION_LENGTH} characters.",
        )

   # Catch malformed claim IDs only when CLM is used as an identifier
    if re.search(r"\bCLM(?=\S)", question, re.IGNORECASE):
        if re.search(r"\bCLM(?!\d)", question, re.IGNORECASE):
            return (
                False,
                "The claim ID format appears invalid. Expected format: CLM followed by digits."
            )

    # Catch malformed policy IDs only when POL is used as an identifier
    if re.search(r"\bPOL(?!\d|ICY\b)", question, re.IGNORECASE):
        return False, "The policy ID format appears invalid. Expected format: POL followed by digits."

    return True, None