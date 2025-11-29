from __future__ import annotations

from typing import Optional

from backend.app.database import Base
from sqlalchemy import Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .enums import RequirementType, MoSCoW, RequirementSource


class Requirement(Base):
    __tablename__ = "requirements"

    id: Mapped[int] = mapped_column(
        ForeignKey("knowledge_items.id", ondelete="CASCADE"), primary_key=True
    )

    requirement_type: Mapped[Optional[RequirementType]] = mapped_column(
        Enum(RequirementType)
    )
    description: Mapped[Optional[str]] = mapped_column(Text)
    priority: Mapped[Optional[MoSCoW]] = mapped_column(Enum(MoSCoW))
    source: Mapped[Optional[RequirementSource]] = mapped_column(Enum(RequirementSource))
    acceptance_criteria: Mapped[Optional[str]] = mapped_column(Text)

    # knowledge_item: Mapped["KnowledgeItem"] = relationship(
    #     "KnowledgeItem", back_populates="requirement"
    # )
