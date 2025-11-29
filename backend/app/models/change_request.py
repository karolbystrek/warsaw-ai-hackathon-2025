from __future__ import annotations

from typing import Optional

from backend.app.database import Base
from sqlalchemy import Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .enums import ChangeType, ImpactLevel, ApprovalStatus


class ChangeRequest(Base):
    __tablename__ = "change_requests"

    id: Mapped[int] = mapped_column(
        ForeignKey("knowledge_items.id", ondelete="CASCADE"), primary_key=True
    )

    change_type: Mapped[Optional[ChangeType]] = mapped_column(Enum(ChangeType))
    description: Mapped[Optional[str]] = mapped_column(Text)
    reason: Mapped[Optional[str]] = mapped_column(Text)

    impact_on_scope: Mapped[Optional[ImpactLevel]] = mapped_column(Enum(ImpactLevel))
    impact_on_budget: Mapped[Optional[ImpactLevel]] = mapped_column(Enum(ImpactLevel))
    impact_on_timeline: Mapped[Optional[ImpactLevel]] = mapped_column(Enum(ImpactLevel))

    approved_by: Mapped[Optional[str]] = mapped_column(String(255))
    approval_status: Mapped[Optional[ApprovalStatus]] = mapped_column(Enum(ApprovalStatus))

    # knowledge_item: Mapped["KnowledgeItem"] = relationship(
    #     "KnowledgeItem", back_populates="change_request"
    # )
