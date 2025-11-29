from __future__ import annotations

from typing import Optional

from backend.app.database import Base
from sqlalchemy import Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .enums import FactType


class Fact(Base):
    __tablename__ = "facts"

    id: Mapped[int] = mapped_column(
        ForeignKey("knowledge_items.id", ondelete="CASCADE"), primary_key=True
    )

    fact_type: Mapped[Optional[FactType]] = mapped_column(Enum(FactType))
    description: Mapped[Optional[str]] = mapped_column(Text)
    source: Mapped[Optional[str]] = mapped_column(String(255))
    source_confidence: Mapped[Optional[float]] = mapped_column(Float)

    # knowledge_item: Mapped["KnowledgeItem"] = relationship(
    #     "KnowledgeItem", back_populates="fact"
    # )
