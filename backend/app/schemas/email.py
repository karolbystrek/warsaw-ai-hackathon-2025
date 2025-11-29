from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from datetime import datetime


class EmailMessageSchema(BaseModel):
    id: int = Field(..., example=1)
    thread_id: int = Field(..., example=10)
    from_address: EmailStr = Field(..., example="sender@example.com")
    to_address: List[EmailStr] = Field(..., example=["recipient1@example.com", "recipient2@example.com"])
    cc_addresses: Optional[List[EmailStr]] = Field(None, example=["cc1@example.com"])
    date: datetime = Field(..., example="2025-11-29T17:45:00")
    topic: Optional[str] = Field(None, example="Meeting Notes")
    content: Optional[str] = Field(None, example="Here is the content of the email...")
    processed: bool = Field(False, example=False)

    class Config:
        from_attributes = True



class Email(BaseModel):
    from_: str = Field(..., alias="from", description="Sender email address")
    to: List[str] = Field(..., description="List of recipient email addresses")
    date: datetime = Field(..., description="Date and time when the email was sent")
    cc: Optional[List[str]] = Field(default=None, alias="CC", description="List of CC recipient email addresses")
    topic: str = Field(..., description="Subject line of the email")
    content: str = Field(..., description="Body content of the email")

    class Config:
        populate_by_name = True

