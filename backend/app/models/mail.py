

from __future__ import annotations

import enum
from datetime import datetime, date
from typing import List, Optional

from .knowledge_item import KnowledgeItem
from .thread import EmailThread
from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    JSON,
    UniqueConstraint,
)
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
)
from backend.app.database import Base


class EmailMessage(Base):
    __tablename__ = "email_messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    external_message_id: Mapped[Optional[str]] = mapped_column(
        String(255), unique=True
    )
    thread_id: Mapped[int] = mapped_column(
        ForeignKey("email_threads.id", ondelete="CASCADE"), nullable=False
    )

    from_address: Mapped[str] = mapped_column(String(255), nullable=False)
    to_addresses: Mapped[Optional[JSON]] = mapped_column(JSON)  # lista adresów
    cc_addresses: Mapped[Optional[JSON]] = mapped_column(JSON)

    sent_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    raw_subject: Mapped[Optional[str]] = mapped_column(String(500))
    raw_body: Mapped[Optional[str]] = mapped_column(Text)

    thread: Mapped[EmailThread] = relationship(back_populates="messages")
    # knowledge_items: Mapped[List[KnowledgeItem]] = relationship(
    #     back_populates="source_message"
    # )
