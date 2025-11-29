from __future__ import annotations

from datetime import datetime
from typing import Optional

from backend.app.database import Base
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .enums import DependencyType


class Dependency(Base):
    __tablename__ = "dependencies"

    id: Mapped[int] = mapped_column(
        ForeignKey("knowledge_items.id", ondelete="CASCADE"), primary_key=True
    )

    dependency_type: Mapped[Optional[DependencyType]] = mapped_column(Enum(DependencyType))
    description: Mapped[Optional[str]] = mapped_column(Text)

    depends_on: Mapped[Optional[str]] = mapped_column(String(255))
    is_blocker: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    expected_resolution_date: Mapped[Optional[datetime]] = mapped_column(DateTime)

    # knowledge_item: Mapped["KnowledgeItem"] = relationship(
    #     "KnowledgeItem", back_populates="dependency"
    # )
