"""
Model konwersacji dla systemu RAG.
Przechowuje historię pytań i odpowiedzi użytkownika.
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    Boolean,
)
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from backend.app.database import Base


class Conversation(Base):
    """Model głównej konwersacji (sesji czatu)"""
    __tablename__ = "conversations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    
    # Identyfikator sesji (może być np. UUID z frontendu)
    session_id: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    
    # Opcjonalna nazwa konwersacji nadana przez użytkownika
    title: Mapped[str | None] = mapped_column(String(500), nullable=True)
    
    # Czy konwersacja jest aktywna czy zarchiwizowana
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=datetime.utcnow, 
        onupdate=datetime.utcnow
    )
    
    # Relacja do wiadomości
    messages: Mapped[list["ConversationMessage"]] = relationship(
        "ConversationMessage",
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="ConversationMessage.created_at"
    )


class ConversationMessage(Base):
    """Model pojedynczej wiadomości w konwersacji"""
    __tablename__ = "conversation_messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    
    # Foreign key do konwersacji
    conversation_id: Mapped[int] = mapped_column(
        Integer, 
        ForeignKey("conversations.id", ondelete="CASCADE"),
        index=True
    )
    
    # Rola: "user" lub "assistant"
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    
    # Treść wiadomości
    content: Mapped[str] = mapped_column(Text, nullable=False)
    
    # Timestamp
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Relacja zwrotna do konwersacji
    conversation: Mapped["Conversation"] = relationship(
        "Conversation",
        back_populates="messages"
    )
