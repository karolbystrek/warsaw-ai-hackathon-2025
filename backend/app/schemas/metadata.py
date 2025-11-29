"""
Schemas for LLM-extracted metadata from email threads
"""
from typing import List, Optional
from pydantic import BaseModel, Field


class Decision(BaseModel):
    """Decision made in the thread"""
    decision: str
    by: Optional[str] = None
    date: Optional[str] = None


class Task(BaseModel):
    """Task extracted from the thread"""
    task: str
    owner: Optional[str] = None
    due: Optional[str] = None
    status: Optional[str] = None


class Deadline(BaseModel):
    """Deadline mentioned in the thread"""
    date: Optional[str] = None
    description: Optional[str] = None


class ThreadMetadataExtraction(BaseModel):
    """LLM-extracted metadata from email thread"""
    summary: str = Field(description="One-sentence summary of the thread topic")
    client_name: str = Field(description="Client or company name (e.g., HRcloud). If unknown: 'Internal' or 'Unknown'")
    project_name: str = Field(description="Project name. Use existing from list if matches, otherwise create new concise business name")
    category: str = Field(description="Topic category (e.g., Finance, Requirements, Legal)")
    participants: List[str] = Field(description="List of main people participating in discussion")
    is_new_project: bool = Field(description="Did you create a NEW project name that wasn't in the list?")
    
    # Extracted structured data
    deadlines: List[Deadline] = Field(default_factory=list, description="All deadlines found in thread")
    decisions: List[Decision] = Field(default_factory=list, description="Decisions made: {decision, by, date}")
    tasks: List[Task] = Field(default_factory=list, description="Tasks extracted: {task, owner, due, status}")
    client_requirements: List[str] = Field(default_factory=list, description="Requirements stated by client")
