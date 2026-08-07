"""
schemas.py
---------------------------------
Pydantic models used for request validation and response serialization.
Keeping these separate from the SQLAlchemy models (models.py) keeps the
API contract independent from the database schema.
"""

from typing import Optional, List
from pydantic import BaseModel, Field, field_validator

DOC_TYPES = [
    "README", "CHANGELOG", "CONTRIBUTING", "LICENSE", "CODE_OF_CONDUCT",
    "INSTALL", "INSTRUCTION", "PROJECT_REVIEW", "API_DOCUMENTATION",
    "ARCHITECTURE", "DEPLOYMENT_GUIDE", "USER_GUIDE",
    "TECHNICAL_DOCUMENTATION", "RELEASE_NOTES", "CUSTOM",
]


# ---------------------------------------------------------------------------
# Documents
# ---------------------------------------------------------------------------
class DocumentCreate(BaseModel):
    title: str = Field(default="Untitled Document", max_length=255)
    project_name: Optional[str] = Field(default="", max_length=255)
    doc_type: str = Field(default="CUSTOM")
    content: str = Field(default="")
    is_ai_generated: bool = False

    @field_validator("doc_type")
    @classmethod
    def _valid_doc_type(cls, v):
        return v if v in DOC_TYPES else "CUSTOM"


class DocumentUpdate(BaseModel):
    title: Optional[str] = Field(default=None, max_length=255)
    project_name: Optional[str] = Field(default=None, max_length=255)
    doc_type: Optional[str] = None
    content: Optional[str] = None

    @field_validator("doc_type")
    @classmethod
    def _valid_doc_type(cls, v):
        if v is None:
            return v
        return v if v in DOC_TYPES else "CUSTOM"


class DocumentOut(BaseModel):
    id: str
    title: str
    project_name: Optional[str] = ""
    doc_type: str
    content: str
    word_count: int
    char_count: int
    is_ai_generated: bool
    created_at: Optional[str]
    updated_at: Optional[str]


# ---------------------------------------------------------------------------
# AI generation
# ---------------------------------------------------------------------------
class GenerateRequest(BaseModel):
    doc_type: str = Field(..., description="One of DOC_TYPES")
    project_name: str = Field(..., min_length=1, max_length=255)
    description: str = Field(default="", max_length=4000)
    tech_stack: Optional[str] = Field(default="", max_length=1000)
    features: Optional[str] = Field(default="", max_length=2000)
    tone: Optional[str] = Field(default="professional")
    extra_instructions: Optional[str] = Field(default="", max_length=2000)
    save: bool = True

    @field_validator("doc_type")
    @classmethod
    def _valid_doc_type(cls, v):
        if v not in DOC_TYPES:
            raise ValueError(f"doc_type must be one of {DOC_TYPES}")
        return v


class GenerateResponse(BaseModel):
    content: str
    doc_type: str
    ai_generated: bool
    document_id: Optional[str] = None
    provider: str


class GithubAssistRequest(BaseModel):
    task: str = Field(..., description="repo_description | repo_topics | repo_names | badges | profile_readme | release_notes")
    project_name: str
    description: Optional[str] = ""
    tech_stack: Optional[str] = ""
    version: Optional[str] = "1.0.0"


# ---------------------------------------------------------------------------
# Markdown tools
# ---------------------------------------------------------------------------
class TocRequest(BaseModel):
    content: str


class TableRequest(BaseModel):
    headers: List[str]
    rows: List[List[str]]
    alignment: Optional[str] = "left"  # left | center | right


class ChecklistRequest(BaseModel):
    items: List[str]
    checked: Optional[List[bool]] = None


class CodeBlockRequest(BaseModel):
    language: str = ""
    code: str = ""


class BadgesRequest(BaseModel):
    project_name: str = Field(..., min_length=1, max_length=255)
    license_name: str = "MIT"


class LinkValidationRequest(BaseModel):
    content: str


# ---------------------------------------------------------------------------
# Templates
# ---------------------------------------------------------------------------
class TemplateCreate(BaseModel):
    name: str = Field(..., max_length=255)
    doc_type: str = "CUSTOM"
    description: Optional[str] = ""
    content: str = ""

    @field_validator("doc_type")
    @classmethod
    def _valid_doc_type(cls, v):
        return v if v in DOC_TYPES else "CUSTOM"


class TemplateOut(BaseModel):
    id: str
    name: str
    doc_type: str
    description: Optional[str] = ""
    content: str
    is_builtin: bool
    created_at: Optional[str]


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
class SettingUpdate(BaseModel):
    key: str
    value: str
