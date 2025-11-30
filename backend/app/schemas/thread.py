
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Any
from datetime import datetime

from backend.app.schemas.email import EmailMessageSchema


class ThreadGrouped(BaseModel):
    thread_id: int = Field(..., example=10)
    content: dict[str, Any] = Field(...)


class ThreadMessageSchema(BaseModel):
    thread_id: int = Field(..., example=10)
    emails: list[EmailMessageSchema] = Field(...)
    project_name: str | None = Field(None)
    client_name: str | None = Field(None)
    category: str | None = Field(None)
    summary: str | None = Field(None)
    decisions: list[dict[str, str]] | None = Field(None, examples=[[
      {
        "decision": "Opłata startowa jest pokrywana przez firmę.",
        "by": "Unknown",
        "date": "2025-04-25"
      }
    ]])

    started_at: Optional[datetime] = Field(None)
    last_message_at: Optional[datetime] = Field(None)

    class Config:
        from_attributes = True
