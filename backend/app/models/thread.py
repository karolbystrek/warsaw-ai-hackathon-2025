

import enum
from datetime import datetime, date
from typing import List, Optional

from .mail import EmailMessage
from .project import Project
from .knowledge_item import KnowledgeItem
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



class EmailThread(Base):
    __tablename__ = "email_threads"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    external_thread_id: Mapped[Optional[str]] = mapped_column(
        String(255), unique=True
    )  # np. Gmail thread id
    subject: Mapped[Optional[str]] = mapped_column(String(500))
    main_client_domain: Mapped[Optional[str]] = mapped_column(String(255))

    project_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("projects.id", ondelete="SET NULL")
    )

    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    last_message_at: Mapped[Optional[datetime]] = mapped_column(DateTime)

    # project: Mapped[Optional[Project]] = relationship(back_populates="email_threads")
    # messages: Mapped[List[EmailMessage]] = relationship(
    #     back_populates="thread", cascade="all, delete-orphan"
    # )
    # knowledge_items: Mapped[List[KnowledgeItem]] = relationship(
    #     back_populates="thread"
    # )