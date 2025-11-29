"""Models package for backend.app.models

This file exposes commonly-used model classes for convenience.
"""

from .project import Project
from .knowledge_item import KnowledgeItem
from .category import Category, KnowledgeItemCategory
from .mail import EmailMessage
from .thread import EmailThread
from .decision import Decision
from .action_item import ActionItem, ActionItemStatus
from .risk import Risk
from .requirement import Requirement
from .change_request import ChangeRequest
from .issue import Issue, IssueStatus
from .dependency import Dependency
from .meeting_event import MeetingEvent
from .fact import Fact

__all__ = [
    "Project",
    "KnowledgeItem",
    "Category",
    "KnowledgeItemCategory",
    "EmailMessage",
    "EmailThread",
    "Decision",
    "ActionItem",
    "ActionItemStatus",
    "Risk",
    "Requirement",
    "ChangeRequest",
    "Issue",
    "IssueStatus",
    "Dependency",
    "MeetingEvent",
    "Fact",
]
