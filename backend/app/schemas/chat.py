"""Schemas for chat API endpoints"""
from typing import List, Optional
from pydantic import BaseModel, Field

from backend.app.schemas.thread import ThreadMessageSchema


class Citation(BaseModel):
    """Cytat ze źródła"""
    source_file: str = Field(..., description="Nazwa pliku źródłowego")
    thread_id: str = Field(..., description="ID wątku emailowego (bez .json)")
    exact_quote: str = Field(..., description="Dokładny cytat z tekstu")
    explanation: str = Field(..., description="Wyjaśnienie kontekstu cytatu")


class ConversationMessage(BaseModel):
    """Pojedyncza wiadomość w historii konwersacji"""
    role: str = Field(..., description="Rola: 'user' lub 'assistant'")
    content: str = Field(..., description="Treść wiadomości")
    citations: Optional[List[Citation]] = Field(None, description="Lista cytatów (dla wiadomości asystenta)")
    threads: Optional[List[ThreadMessageSchema]] = Field(None, description="Lista wątków (dla wiadomości asystenta)")


class ChatRequest(BaseModel):
    """Request do endpointa /api/chat/ask"""
    question: str = Field(..., description="Pytanie użytkownika", min_length=1)
    conversation_history: List[ConversationMessage] = Field(
        default_factory=list, 
        description="Historia poprzednich wiadomości w tej konwersacji"
    )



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


class EmailMessageResponse(BaseModel):
    """Pojedyncza wiadomość w wątku"""
    id: int
    from_: Optional[str] = Field(None, alias="from")
    to: Optional[str] = None
    cc: Optional[str] = None
    date: Optional[str] = None
    subject: Optional[str] = None
    content: Optional[str] = None
    
    class Config:
        populate_by_name = True


class ThreadResponse(BaseModel):
    """Response dla GET /threads/{thread_id}"""
    thread_id: str = Field(..., description="ID wątku")
    source_file: str = Field(..., description="Nazwa pliku źródłowego")
    metadata: dict = Field(default_factory=dict, description="Metadata wątku (anonymization mappings + LLM data)")
    original_data: dict = Field(default_factory=dict, description="Oryginalne dane wątku (messages)")
    success: bool = Field(True)


class ProjectSummaryRequest(BaseModel):
    """Request do endpointa /api/chat/project-summary"""
    project_name: str = Field(..., description="Nazwa projektu do podsumowania")


class ProjectSummaryResponse(BaseModel):
    """Response z endpointa /api/chat/project-summary"""
    project_name: str = Field(..., description="Nazwa projektu")
    summary: str = Field(..., description="Ogólne podsumowanie projektu")
    next_actions: str = Field(..., description="Następne kroki do wykonania")
    threads_analyzed: int = Field(..., description="Liczba przeanalizowanych wątków")
    metadata: dict = Field(default_factory=dict, description="Agregowane metadane projektu")
    success: bool = Field(True, description="Czy operacja się powiodła")
