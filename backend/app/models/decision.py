from __future__ import annotations

from datetime import datetime
from typing import Optional

from backend.app.database import Base
from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship


class Decision(Base):
    __tablename__ = "decisions"

    id: Mapped[int] = mapped_column(
        ForeignKey("knowledge_items.id", ondelete="CASCADE"), primary_key=True
    )

    decision_type: Mapped[Optional[str]] = mapped_column(String(100))
    description: Mapped[Optional[str]] = mapped_column(Text)

    decided_by: Mapped[Optional[str]] = mapped_column(String(255))
    stakeholders: Mapped[Optional[JSON]] = mapped_column(JSON)

    decision_date: Mapped[Optional[datetime]] = mapped_column(DateTime)
    effective_from: Mapped[Optional[datetime]] = mapped_column(DateTime)
    effective_to: Mapped[Optional[datetime]] = mapped_column(DateTime)

    # knowledge_item: Mapped["KnowledgeItem"] = relationship(
    #     "KnowledgeItem", back_populates="decision"
    # )
