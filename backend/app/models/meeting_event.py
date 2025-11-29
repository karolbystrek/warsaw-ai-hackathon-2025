from __future__ import annotations

from datetime import datetime
from typing import Optional

from backend.app.database import Base
from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .enums import EventType


class MeetingEvent(Base):
    __tablename__ = "meeting_events"

    id: Mapped[int] = mapped_column(
        ForeignKey("knowledge_items.id", ondelete="CASCADE"), primary_key=True
    )

    event_type: Mapped[Optional[EventType]] = mapped_column(Enum(EventType))
    title: Mapped[Optional[str]] = mapped_column(String(500))

    start_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    end_time: Mapped[Optional[datetime]] = mapped_column(DateTime)

    participants: Mapped[Optional[JSON]] = mapped_column(JSON)
    agenda: Mapped[Optional[str]] = mapped_column(Text)
    outcomes_summary: Mapped[Optional[str]] = mapped_column(Text)

    # knowledge_item: Mapped["KnowledgeItem"] = relationship(
    #     "KnowledgeItem", back_populates="meeting_event"
    # )
