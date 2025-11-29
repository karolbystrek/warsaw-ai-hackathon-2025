from __future__ import annotations

from datetime import datetime, date
from typing import List, Optional, TYPE_CHECKING

from backend.app.database import Base
from sqlalchemy import Date, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship


# Keep Project class here (only project-level model). Other classes moved
# to their own modules inside `backend/app/models/`.


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    client_name: Mapped[Optional[str]] = mapped_column(String(255))
    description: Mapped[Optional[str]] = mapped_column(Text)
    status: Mapped[Optional[str]] = mapped_column(String(50))  # np. ACTIVE, CLOSED itd.
    start_date: Mapped[Optional[date]] = mapped_column(Date)
    end_date: Mapped[Optional[date]] = mapped_column(Date)

    # created_at: Mapped[datetime] = mapped_column(
    #     DateTime, default=datetime.utcnow, nullable=False
    # )
    # updated_at: Mapped[datetime] = mapped_column(
    #     DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    # )

    # relationships
    # Import model names only for type checking to satisfy editors (no runtime import)
    # if TYPE_CHECKING:  # pragma: no cover - typing-only imports
    #     from .thread import EmailThread
    #     from .knowledge_item import KnowledgeItem

    # email_threads: Mapped[List["EmailThread"]] = relationship(
    #     back_populates="project", cascade="all, delete-orphan"
    # )
    # knowledge_items: Mapped[List["KnowledgeItem"]] = relationship(
    #     back_populates="project"
    # )

