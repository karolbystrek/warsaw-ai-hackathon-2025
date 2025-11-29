from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from backend.app.database import Base
from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .enums import KnowledgeItemType, KnowledgeItemStatus


class KnowledgeItem(Base):
    __tablename__ = "knowledge_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    project_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("projects.id", ondelete="SET NULL")
    )
    thread_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("email_threads.id", ondelete="SET NULL")
    )
    source_message_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("email_messages.id", ondelete="SET NULL")
    )

    type: Mapped[KnowledgeItemType] = mapped_column(
        Enum(KnowledgeItemType), nullable=False
    )
    status: Mapped[KnowledgeItemStatus] = mapped_column(
        Enum(KnowledgeItemStatus), default=KnowledgeItemStatus.ACTIVE, nullable=False
    )

    title: Mapped[Optional[str]] = mapped_column(String(500))
    raw_snippet: Mapped[Optional[str]] = mapped_column(Text)
    llm_summary: Mapped[Optional[str]] = mapped_column(Text)

    author: Mapped[Optional[str]] = mapped_column(String(255))
    participants: Mapped[Optional[JSON]] = mapped_column(JSON)

    created_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    extracted_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    tags: Mapped[Optional[JSON]] = mapped_column(JSON)

    # parent relations (use string names to avoid import cycles)
    # project: Mapped[Optional["Project"]] = relationship(
    #     "Project", back_populates="knowledge_items"
    # )
    # thread: Mapped[Optional["EmailThread"]] = relationship(
    #     "EmailThread", back_populates="knowledge_items"
    # )
    # source_message: Mapped[Optional["EmailMessage"]] = relationship(
    #     "EmailMessage", back_populates="knowledge_items"
    # )

    # # one-to-one detail relationships
    # decision: Mapped[Optional["Decision"]] = relationship(
    #     "Decision", back_populates="knowledge_item", uselist=False
    # )
    # action_item: Mapped[Optional["ActionItem"]] = relationship(
    #     "ActionItem", back_populates="knowledge_item", uselist=False
    # )
    # risk: Mapped[Optional["Risk"]] = relationship(
    #     "Risk", back_populates="knowledge_item", uselist=False
    # )
    # requirement: Mapped[Optional["Requirement"]] = relationship(
    #     "Requirement", back_populates="knowledge_item", uselist=False
    # )
    # change_request: Mapped[Optional["ChangeRequest"]] = relationship(
    #     "ChangeRequest", back_populates="knowledge_item", uselist=False
    # )
    # issue: Mapped[Optional["Issue"]] = relationship(
    #     "Issue", back_populates="knowledge_item", uselist=False
    # )
    # dependency: Mapped[Optional["Dependency"]] = relationship(
    #     "Dependency", back_populates="knowledge_item", uselist=False
    # )
    # meeting_event: Mapped[Optional["MeetingEvent"]] = relationship(
    #     "MeetingEvent", back_populates="knowledge_item", uselist=False
    # )
    # fact: Mapped[Optional["Fact"]] = relationship(
    #     "Fact", back_populates="knowledge_item", uselist=False
    # )

    # categories: Mapped[List["Category"]] = relationship(
    #     "Category",
    #     secondary="knowledge_item_categories",
    #     back_populates="knowledge_items",
    # )
