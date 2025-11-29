from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from datetime import datetime

class Email(BaseModel):
    from_: str = Field(..., alias="from", description="Sender email address")
    to: List[str] = Field(..., description="List of recipient email addresses")
    date: datetime = Field(..., description="Date and time when the email was sent")
    cc: Optional[List[str]] = Field(default=None, alias="CC", description="List of CC recipient email addresses")
    topic: str = Field(..., description="Subject line of the email")
    content: str = Field(..., description="Body content of the email")

    class Config:
        populate_by_name = True

