"""
models.py
---------------------------------
SQLAlchemy ORM models for AI Markdown Studio.

Tables
------
documents  - every saved / generated markdown document (also serves as History)
templates  - reusable markdown templates (built-in + user-created)
settings   - single-row-per-key application settings (theme, default model, etc.)
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, String, Text, DateTime, Integer, Boolean
from sqlalchemy.orm import validates

from database import Base


def _uuid() -> str:
    return uuid.uuid4().hex


def utcnow() -> datetime:
    """Naive UTC datetime (SQLite has no timezone-aware column type).

    Equivalent to the deprecated datetime.utcnow(), implemented without
    triggering Python's DeprecationWarning.
    """
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Document(Base):
    """A markdown document created, generated, or edited by the user."""

    __tablename__ = "documents"

    id = Column(String(32), primary_key=True, default=_uuid)
    title = Column(String(255), nullable=False, default="Untitled Document")
    project_name = Column(String(255), nullable=True, default="")
    doc_type = Column(String(64), nullable=False, default="CUSTOM")
    content = Column(Text, nullable=False, default="")
    word_count = Column(Integer, nullable=False, default=0)
    char_count = Column(Integer, nullable=False, default=0)
    is_ai_generated = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    @validates("content")
    def _recompute_counts(self, key, value):
        text = value or ""
        self.char_count = len(text)
        self.word_count = len(text.split())
        return value

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "project_name": self.project_name,
            "doc_type": self.doc_type,
            "content": self.content,
            "word_count": self.word_count,
            "char_count": self.char_count,
            "is_ai_generated": self.is_ai_generated,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class Template(Base):
    """A reusable markdown template that can be inserted into the editor."""

    __tablename__ = "templates"

    id = Column(String(32), primary_key=True, default=_uuid)
    name = Column(String(255), nullable=False)
    doc_type = Column(String(64), nullable=False, default="CUSTOM")
    description = Column(String(500), nullable=True, default="")
    content = Column(Text, nullable=False, default="")
    is_builtin = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "doc_type": self.doc_type,
            "description": self.description,
            "content": self.content,
            "is_builtin": self.is_builtin,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Setting(Base):
    """Simple key/value application settings store."""

    __tablename__ = "settings"

    key = Column(String(128), primary_key=True)
    value = Column(Text, nullable=True, default="")

    def to_dict(self):
        return {"key": self.key, "value": self.value}
