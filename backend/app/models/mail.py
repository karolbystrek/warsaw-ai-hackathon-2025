from __future__ import annotations

import enum
from datetime import datetime, date
from typing import List, Optional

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
    thread_id: Mapped[int] = mapped_column(ForeignKey("email_threads.id", ondelete="CASCADE"))

    from_address: Mapped[str] = mapped_column(String(255), nullable=False)
    to_address: Mapped[str] = mapped_column()
    cc_addresses: Mapped[list[str] | None] = mapped_column(nullable=True)
    date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    topic: Mapped[Optional[str]] = mapped_column(String(500))
    content: Mapped[Optional[str]] = mapped_column(Text)

    identifier_key: Mapped[list[str] | None] = mapped_column(nullable=True)
    identifier_value: Mapped[list[str] | None] = mapped_column(nullable=True)
