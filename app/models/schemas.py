from typing import List, Optional
from pydantic import BaseModel, Field


class Chunk(BaseModel):
    doc_id: Optional[str] = None
    score: Optional[float] = None
    text: str


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5


class SearchResponse(BaseModel):
    query: str
    results: List[Chunk] = Field(default_factory=list)
