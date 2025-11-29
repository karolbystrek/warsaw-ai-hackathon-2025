"""Schemas for chat API endpoints"""
from typing import List, Optional
from pydantic import BaseModel, Field

from backend.app.schemas.thread import ThreadMessageSchema


class ChatRequest(BaseModel):
    """Request do endpointa /api/chat/ask"""
    question: str = Field(..., description="Pytanie użytkownika", min_length=1)


class Citation(BaseModel):
    """Cytat ze źródła"""
    source_file: str = Field(..., description="Nazwa pliku źródłowego")
    thread_id: str = Field(..., description="ID wątku emailowego (bez .json)")
    exact_quote: str = Field(..., description="Dokładny cytat z tekstu")
    explanation: str = Field(..., description="Wyjaśnienie kontekstu cytatu")


class ChatResponse(BaseModel):
    """Response z endpointa /api/chat/ask"""
    answer: str = Field(..., description="Odpowiedź asystenta")
    citations: List[Citation] = Field(default_factory=list, description="Lista cytatów")
    threads: list[ThreadMessageSchema] = Field(description="Lista unikalnych wątków")
    success: bool = Field(True, description="Czy operacja się powiodła")


class ChatErrorResponse(BaseModel):
    """Response w przypadku błędu"""
    success: bool = Field(False)
    error: str = Field(..., description="Opis błędu")


class ThreadMetadata(BaseModel):
    """Metadata wątku emailowego"""
    summary: Optional[str] = None
    client_name: Optional[str] = None
    project_name: Optional[str] = None
    category: Optional[str] = None
    participants: List[str] = Field(default_factory=list)
    is_new_project: bool = False


class ThreadOriginalData(BaseModel):
    """Oryginalne dane wątku"""
    subject: str
    context: str


class ThreadResponse(BaseModel):
    """Response dla GET /threads/{thread_id}"""
    thread_id: str = Field(..., description="ID wątku (nazwa pliku bez .json)")
    source_file: str = Field(..., description="Nazwa pliku źródłowego")
    metadata: ThreadMetadata
    original_data: ThreadOriginalData
    success: bool = Field(True)
