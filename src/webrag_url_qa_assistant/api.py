"""HTTP interface for transparent retrieval over supplied URL chunks."""
from typing import Any
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from . import core

app = FastAPI(title="WebRAG Assistant - URL-Based Q&A System", version="1.1.0",
              description="Lexical retrieval over supplied page chunks, with source URLs and matched terms.")

class AnalyzeRequest(BaseModel):
    records: list[dict[str, Any]]
    question: str
    top_k: int = Field(default=3, ge=1, le=20)

@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "webrag_url_qa_assistant"}

@app.post("/analyze")
def analyze(payload: AnalyzeRequest) -> dict[str, Any]:
    errors = core.validate_records(payload.records)
    if errors:
        raise HTTPException(status_code=422, detail=errors)
    try:
        result = core.analyze(payload.records, question=payload.question, top_k=payload.top_k)
        return {"result": result}
    except (ValueError, KeyError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
