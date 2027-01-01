from fastapi import FastAPI
from pydantic import BaseModel
from app.rag import answer

app = FastAPI(title="Hotel RAG Service")


class ChatRequest(BaseModel):
    question: str


class Source(BaseModel):
    source: str
    section: str
    score: float


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    return answer(req.question)