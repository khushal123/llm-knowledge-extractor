from sqlalchemy import String, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column
from typing import Optional, Dict, Any, List
from app.models.base import BaseModel


class Analysis(BaseModel):
    __tablename__ = "analyses"
    original_text: Mapped[str] = mapped_column(Text, nullable=False)
    title: Mapped[Optional[str]] = mapped_column(String(500))
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    topics: Mapped[List[str]] = mapped_column(JSON)
    sentiment: Mapped[str] = mapped_column(String(20), nullable=False)
    keywords: Mapped[List[str]] = mapped_column(JSON)
    extra_metadata: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON)
