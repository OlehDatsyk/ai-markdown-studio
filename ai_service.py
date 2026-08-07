"""
ai_service.py
---------------------------------
Thin abstraction over AI providers used for document generation.

Primary provider: OpenAI (Responses/Chat Completions API).
Optional providers: Anthropic Claude, Google Gemini (enabled by setting
the relevant API key + AI_PROVIDER env var).

If no provider key is configured, generation automatically falls back to
the deterministic templates in markdown_generator.py so the application
remains fully functional with zero external configuration.
"""

import os
import logging
from typing import Tuple

from markdown_generator import (
    SYSTEM_PROMPT,
    build_prompt,
    fallback_generate,
    build_github_assist_prompt,
    fallback_github_assist,
)

logger = logging.getLogger("ai_markdown_studio.ai_service")

AI_PROVIDER = os.getenv("AI_PROVIDER", "openai").lower()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")


class AIGenerationError(Exception):
    """Raised when an AI provider call fails after all retries."""


def provider_configured() -> bool:
    if AI_PROVIDER == "openai":
        return bool(OPENAI_API_KEY)
    if AI_PROVIDER == "anthropic":
        return bool(ANTHROPIC_API_KEY)
    if AI_PROVIDER == "gemini":
        return bool(GEMINI_API_KEY)
    return False


def _call_openai(user_prompt: str) -> str:
    from openai import OpenAI

    client = OpenAI(api_key=OPENAI_API_KEY)
    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.6,
        max_tokens=3000,
    )
    return response.choices[0].message.content.strip()


def _call_anthropic(user_prompt: str) -> str:
    import anthropic

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    message = client.messages.create(
        model=ANTHROPIC_MODEL,
        max_tokens=3000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )
    return "".join(block.text for block in message.content if hasattr(block, "text")).strip()


def _call_gemini(user_prompt: str) -> str:
    import google.generativeai as genai

    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel(GEMINI_MODEL, system_instruction=SYSTEM_PROMPT)
    result = model.generate_content(user_prompt)
    return result.text.strip()


def generate_document(doc_type: str, project_name: str, description: str = "",
                       tech_stack: str = "", features: str = "",
                       tone: str = "professional",
                       extra_instructions: str = "") -> Tuple[str, bool, str]:
    """
    Generate a Markdown document.

    Returns a tuple of (content, ai_generated: bool, provider: str).
    Falls back to deterministic templates on missing keys or API errors,
    so this function never raises for the caller under normal operation.
    """
    prompt = build_prompt(
        doc_type, project_name, description, tech_stack, features, tone, extra_instructions
    )

    if provider_configured():
        try:
            if AI_PROVIDER == "openai":
                content = _call_openai(prompt)
            elif AI_PROVIDER == "anthropic":
                content = _call_anthropic(prompt)
            elif AI_PROVIDER == "gemini":
                content = _call_gemini(prompt)
            else:
                raise AIGenerationError(f"Unknown AI_PROVIDER: {AI_PROVIDER}")

            if content:
                return content, True, AI_PROVIDER
            logger.warning("AI provider returned empty content, using fallback.")
        except Exception as exc:  # noqa: BLE001 - we deliberately degrade gracefully
            logger.error("AI generation failed (%s): %s", AI_PROVIDER, exc)

    content = fallback_generate(
        doc_type, project_name, description, tech_stack, features, extra_instructions
    )
    return content, False, "offline-template"


def github_assist(task: str, project_name: str, description: str = "",
                   tech_stack: str = "", version: str = "1.0.0") -> str:
    """
    GitHub Assistant: repo descriptions, topics, name suggestions, badges,
    profile README sections, and release notes. Falls back to deterministic
    generation when no AI provider key is configured.
    """
    prompt = build_github_assist_prompt(task, project_name, description, tech_stack, version)

    if provider_configured():
        try:
            if AI_PROVIDER == "openai":
                content = _call_openai(prompt)
            elif AI_PROVIDER == "anthropic":
                content = _call_anthropic(prompt)
            elif AI_PROVIDER == "gemini":
                content = _call_gemini(prompt)
            else:
                raise AIGenerationError(f"Unknown AI_PROVIDER: {AI_PROVIDER}")
            if content:
                return content
            logger.warning("AI provider returned empty content for github_assist, using fallback.")
        except Exception as exc:  # noqa: BLE001
            logger.error("github_assist AI generation failed (%s): %s", AI_PROVIDER, exc)

    return fallback_github_assist(task, project_name, description, tech_stack, version)
