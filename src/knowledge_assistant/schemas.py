from pydantic import BaseModel, Field
from typing import Any

class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)

class SourceItem(BaseModel):
    file: str
    page: int | None = None
    snippet: str
    chunk_id: str

class AskResponse(BaseModel):
    answer: str
    sources: list[SourceItem]
    confidence: float
    grounded: bool

class HealthResponse(BaseModel):
    status: str
    indexed_chunks: int
