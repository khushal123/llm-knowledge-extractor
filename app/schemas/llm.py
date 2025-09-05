from pydantic import BaseModel
from typing import Optional


class LLMResponse(BaseModel):
    title: Optional[str]
    summary: str
    topics: list[str]
    sentiment: str
    keywords: list[str]
    success: bool
    error: Optional[str] = None