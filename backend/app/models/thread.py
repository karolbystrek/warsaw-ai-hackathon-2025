import enum
from datetime import datetime, date
from typing import List, Optional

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


class SearchBy(str, enum.Enum):
    PROJECTS = "projects"
    CLIENTS = "clients"
    DEADLINE = "deadlines"
    SUMMARY = "summary"
    CATEGORY = "category"


class EmailThread(Base):
    __tablename__ = "email_threads"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    metadata_: Mapped[dict | None] = mapped_column(JSON, nullable=True)  # Full metadata (anonymization + LLM)

    # Denormalized fields for faster filtering/searching
    project_name: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    client_name: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    category: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)

    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    last_message_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

