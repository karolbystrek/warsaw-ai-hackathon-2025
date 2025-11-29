from __future__ import annotations

import enum
from datetime import datetime
from typing import Optional

from backend.app.database import Base
from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .enums import Priority


class ActionItemStatus(str, enum.Enum):
    OPEN = "OPEN"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"
    CANCELLED = "CANCELLED"


class ActionItem(Base):
    __tablename__ = "action_items"

    id: Mapped[int] = mapped_column(
        ForeignKey("knowledge_items.id", ondelete="CASCADE"), primary_key=True
    )

    assignee: Mapped[Optional[str]] = mapped_column(String(255))
    creator: Mapped[Optional[str]] = mapped_column(String(255))

    description: Mapped[Optional[str]] = mapped_column(Text)

    due_date: Mapped[Optional[datetime]] = mapped_column(DateTime)
    priority: Mapped[Optional[Priority]] = mapped_column(Enum(Priority))
    status: Mapped[ActionItemStatus] = mapped_column(
        Enum(ActionItemStatus), default=ActionItemStatus.OPEN, nullable=False
    )

    checklist_index: Mapped[Optional[int]] = mapped_column(Integer)

    # knowledge_item: Mapped["KnowledgeItem"] = relationship(
    #     "KnowledgeItem", back_populates="action_item"
    # )
