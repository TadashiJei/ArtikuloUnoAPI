from typing import List, Optional
from pydantic import BaseModel, Field


class WebSource(BaseModel):
    title: Optional[str] = None
    url: str
    snippet: Optional[str] = None


class CorpusSource(BaseModel):
    doc_id: Optional[str] = None
    url: Optional[str] = None
    title: Optional[str] = None
    score: Optional[float] = None


class AnswerRequest(BaseModel):
    question: str
    top_k: int = 5
    use_cse: bool = True
    web_k: int = 3


class AnswerResponse(BaseModel):
    answer: str
    corpus_sources: List[CorpusSource] = Field(default_factory=list)
    web_sources: List[WebSource] = Field(default_factory=list)
