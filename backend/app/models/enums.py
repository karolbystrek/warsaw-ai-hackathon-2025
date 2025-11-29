#---------------------------
# Enums
# ---------------------------

import enum


class KnowledgeItemType(str, enum.Enum):
    DECISION = "DECISION"
    ACTION_ITEM = "ACTION_ITEM"
    RISK = "RISK"
    REQUIREMENT = "REQUIREMENT"
    CHANGE = "CHANGE"
    ISSUE = "ISSUE"
    DEPENDENCY = "DEPENDENCY"
    MEETING = "MEETING"
    FACT = "FACT"


class KnowledgeItemStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    RESOLVED = "RESOLVED"
    REJECTED = "REJECTED"
    DEPRECATED = "DEPRECATED"


class Priority(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class MoSCoW(str, enum.Enum):
    MUST = "MUST"
    SHOULD = "SHOULD"
    COULD = "COULD"
    WONT = "WONT"


class RiskProbability(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class Severity(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class ChangeType(str, enum.Enum):
    ADD = "ADD"
    REMOVE = "REMOVE"
    MODIFY = "MODIFY"
    POSTPONE = "POSTPONE"


class ImpactLevel(str, enum.Enum):
    NONE = "NONE"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class ApprovalStatus(str, enum.Enum):
    PROPOSED = "PROPOSED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class IssueType(str, enum.Enum):
    BUG = "BUG"
    DELAY = "DELAY"
    CONFIG_ERROR = "CONFIG_ERROR"
    OTHER = "OTHER"


class DependencyType(str, enum.Enum):
    TECHNICAL = "TECHNICAL"
    ORGANIZATIONAL = "ORGANIZATIONAL"
    CONTRACTUAL = "CONTRACTUAL"
    EXTERNAL_VENDOR = "EXTERNAL_VENDOR"
    OTHER = "OTHER"


class EventType(str, enum.Enum):
    MEETING = "MEETING"
    WORKSHOP = "WORKSHOP"
    DEMO = "DEMO"
    DEADLINE = "DEADLINE"
    MILESTONE = "MILESTONE"


class FactType(str, enum.Enum):
    CLIENT_PROFILE = "CLIENT_PROFILE"
    PRODUCT_INFO = "PRODUCT_INFO"
    PROCESS_DESCRIPTION = "PROCESS_DESCRIPTION"
    LEGAL_CONSTRAINT = "LEGAL_CONSTRAINT"
    KPI = "KPI"
    OTHER = "OTHER"


class RequirementType(str, enum.Enum):
    BUSINESS = "BUSINESS"
    FUNCTIONAL = "FUNCTIONAL"
    NONFUNCTIONAL = "NONFUNCTIONAL"


class RequirementSource(str, enum.Enum):
    CLIENT_REQUEST = "CLIENT_REQUEST"
    INTERNAL = "INTERNAL"
    OTHER = "OTHER"

