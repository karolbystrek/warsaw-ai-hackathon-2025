from __future__ import annotations

from typing import Optional

from backend.app.database import Base
from sqlalchemy import ForeignKey, Integer, JSON, String, Text, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .enums import RiskProbability, Severity


class Risk(Base):
    __tablename__ = "risks"

    id: Mapped[int] = mapped_column(
        ForeignKey("knowledge_items.id", ondelete="CASCADE"), primary_key=True
    )

    risk_description: Mapped[Optional[str]] = mapped_column(Text)
    cause: Mapped[Optional[str]] = mapped_column(Text)
    impact: Mapped[Optional[str]] = mapped_column(Text)

    probability: Mapped[Optional[RiskProbability]] = mapped_column(
        Enum(RiskProbability)
    )
    severity: Mapped[Optional[Severity]] = mapped_column(Enum(Severity))

    mitigation_plan: Mapped[Optional[str]] = mapped_column(Text)
    owner: Mapped[Optional[str]] = mapped_column(String(255))

    # knowledge_item: Mapped["KnowledgeItem"] = relationship(
    #     "KnowledgeItem", back_populates="risk"
    # )
