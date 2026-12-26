
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.agent.graph import ask_insurance_assistant

app = FastAPI(
    title="Insurance Intelligence API",
    description="Insurance claims and policy assistant",
    version="1.0.0",
)


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    question: str
    answer: str
    intent: str | None = None
    sources: list = []


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "Insurance Intelligence API",
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    try:
        result = ask_insurance_assistant(
            request.question.strip()
        )

        return {
            "question": request.question,
            "answer": result.get("answer", ""),
            "intent": result.get("intent"),
            "sources": result.get("sources", []),
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to process the question.",
        ) from exc
