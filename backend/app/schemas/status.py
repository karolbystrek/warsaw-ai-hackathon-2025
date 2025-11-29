
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from datetime import datetime

from backend.app.schemas.email import EmailMessageSchema


class StatusSchema(BaseModel):
    processed: int = Field(...)
    total_count: int = Field(...)

    class Config:
        from_attributes = True
