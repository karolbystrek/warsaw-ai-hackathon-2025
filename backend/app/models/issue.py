from __future__ import annotations

import enum
from datetime import datetime
from typing import Optional

from backend.app.database import Base
from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .enums import IssueType, Severity


class IssueStatus(str, enum.Enum):
    OPEN = "OPEN"
    INVESTIGATING = "INVESTIGATING"
    RESOLVED = "RESOLVED"


class Issue(Base):
    __tablename__ = "issues"

    id: Mapped[int] = mapped_column(
        ForeignKey("knowledge_items.id", ondelete="CASCADE"), primary_key=True
    )

    issue_type: Mapped[Optional[IssueType]] = mapped_column(Enum(IssueType))
    description: Mapped[Optional[str]] = mapped_column(Text)

    detected_by: Mapped[Optional[str]] = mapped_column(String(255))
    detected_at: Mapped[Optional[datetime]] = mapped_column(DateTime)

    severity: Mapped[Optional[Severity]] = mapped_column(Enum(Severity))
    status: Mapped[IssueStatus] = mapped_column(
        Enum(IssueStatus), default=IssueStatus.OPEN, nullable=False
    )

    root_cause: Mapped[Optional[str]] = mapped_column(Text)
    workaround: Mapped[Optional[str]] = mapped_column(Text)

    # knowledge_item: Mapped["KnowledgeItem"] = relationship(
    #     "KnowledgeItem", back_populates="issue"
    # )
