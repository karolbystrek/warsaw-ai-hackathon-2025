
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from datetime import datetime

from backend.app.schemas.email import EmailMessageSchema


class ThreadMessageSchema(BaseModel):
    thread_id: int = Field(..., example=10)
    emails: list[EmailMessageSchema] = Field(...)

    class Config:
        from_attributes = True