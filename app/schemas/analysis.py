from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Dict, Any
from app.schemas.base import BaseSchema


class AnalysisCreate(BaseModel):
    text: str = Field(min_length=1, description="Text to analyze")


class AnalysisResponse(BaseSchema):
    original_text: str
    title: Optional[str]
    summary: str
    topics: List[str]
    sentiment: str
    keywords: List[str]
    extra_metadata: Optional[Dict[str, Any]] = None
    
    @field_validator('sentiment')
    @classmethod
    def validate_sentiment(cls, v: str) -> str:
        """Validate sentiment field, defaulting to neutral for invalid values"""
        if v not in ['positive', 'neutral', 'negative']:
            return 'neutral'
        return v


class AnalysisSearchResponse(BaseModel):
    analyses: List[AnalysisResponse]
    total: int
    page: int
    page_size: int
