"""
markdown_generator.py
---------------------------------
Builds the AI prompt for every supported document type, and provides a
deterministic, template-based fallback generator that runs even when no
AI API key is configured. This means AI Markdown Studio is fully usable
out of the box, with AI generation becoming available the moment a key
is added to .env.
"""

from datetime import date
from typing import Dict


# ---------------------------------------------------------------------------
# System prompt shared by every generation call
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = (
    "You are a principal technical writer who produces professional, "
    "GitHub-flavored Markdown documentation. Always follow GitHub best "
    "practices: clear headings, a table of contents for long documents, "
    "fenced code blocks with language tags, badges where appropriate, "
    "and concise, well-organized prose. Never wrap your entire answer in "
    "a code fence. Return only the finished Markdown document, with no "
    "preamble or explanation before or after it."
)


def build_prompt(doc_type: str, project_name: str, description: str,
                  tech_stack: str = "", features: str = "",
                  tone: str = "professional", extra_instructions: str = "") -> str:
    """Compose the user prompt sent to the AI provider for a given doc type."""

    base = (
        f"Project name: {project_name}\n"
        f"Project description: {description or 'Not provided - infer a reasonable one.'}\n"
        f"Technology stack: {tech_stack or 'Not specified - infer sensible defaults.'}\n"
        f"Key features: {features or 'Not specified - infer sensible defaults.'}\n"
        f"Tone: {tone}\n"
    )
    if extra_instructions:
        base += f"Additional instructions: {extra_instructions}\n"

    instructions: Dict[str, str] = {
        "README": (
            "Write a complete professional README.md. Include: title, short "
            "tagline, badges placeholder line, Overview, Features, Tech "
            "Stack, Architecture (short), Installation, Configuration, "
            "Environment Variables table, Usage examples, Deployment "
            "(Render and Railway sections), Contributing (link to "
            "CONTRIBUTING.md), License, and Future Improvements."
        ),
        "CHANGELOG": (
            "Write a CHANGELOG.md following the 'Keep a Changelog' format "
            "with an 'Unreleased' section and a first dated 1.0.0 release "
            "containing Added, Changed, Fixed, and Removed subsections."
        ),
        "CONTRIBUTING": (
            "Write a CONTRIBUTING.md covering: how to report bugs, how to "
            "propose features, development setup, coding style, branch "
            "naming, commit message conventions, the pull request process, "
            "and a code review checklist."
        ),
        "LICENSE": (
            "Recommend 2-3 suitable open-source licenses for this project "
            "based on its description, explain the trade-offs of each in a "
            "short comparison table, and give a clear final recommendation."
        ),
        "CODE_OF_CONDUCT": (
            "Write a CODE_OF_CONDUCT.md based on the spirit of the "
            "Contributor Covenant: our pledge, our standards, enforcement "
            "responsibilities, scope, enforcement guidelines, and "
            "attribution."
        ),
        "INSTALL": (
            "Write an INSTALL.md with prerequisites, step-by-step local "
            "installation instructions, environment variable setup, and "
            "verification steps to confirm the install worked."
        ),
        "INSTRUCTION": (
            "Write a complete beginner-friendly INSTRUCTION.md that "
            "explains, step by step, in plain language: installing "
            "Python, installing Git, installing Visual Studio Code, "
            "creating a virtual environment, installing dependencies, "
            "setting API keys, running the app locally, deploying to "
            "Render, deploying to Railway, and a troubleshooting section."
        ),
        "PROJECT_REVIEW": (
            "Write a PROJECT_REVIEW.md that reviews the project's "
            "architecture, code quality, security, performance, and "
            "scalability, and lists concrete, prioritized recommendations "
            "and future feature ideas."
        ),
        "API_DOCUMENTATION": (
            "Write API_DOCUMENTATION.md documenting REST endpoints. For "
            "each endpoint include method, path, description, request "
            "body/params, a JSON example response, and possible error "
            "codes. Organize by resource."
        ),
        "ARCHITECTURE": (
            "Write ARCHITECTURE.md describing the system architecture: a "
            "high-level overview, component responsibilities, data flow, "
            "the database schema, and key design decisions with their "
            "trade-offs."
        ),
        "DEPLOYMENT_GUIDE": (
            "Write DEPLOYMENT_GUIDE.md with clear, separate step-by-step "
            "instructions for deploying to Render and to Railway, "
            "including required environment variables, build command, "
            "start command, and post-deploy verification steps."
        ),
        "USER_GUIDE": (
            "Write a USER_GUIDE.md aimed at end users (not developers): "
            "getting started, a tour of the main features, common "
            "workflows, and a FAQ."
        ),
        "TECHNICAL_DOCUMENTATION": (
            "Write TECHNICAL_DOCUMENTATION.md covering system design, "
            "module responsibilities, data models, key algorithms, and "
            "notable engineering decisions, aimed at engineers joining "
            "the project."
        ),
        "RELEASE_NOTES": (
            "Write RELEASE_NOTES.md for the current release: a short "
            "summary, highlights, new features, bug fixes, breaking "
            "changes, and upgrade instructions."
        ),
        "CUSTOM": "Write a well-structured, professional Markdown document.",
    }

    task = instructions.get(doc_type, instructions["CUSTOM"])
    return f"{base}\nTask: {task}\n"


# ---------------------------------------------------------------------------
# Deterministic fallback generator (used when no AI provider is configured)
# ---------------------------------------------------------------------------
def fallback_generate(doc_type: str, project_name: str, description: str,
                       tech_stack: str = "", features: str = "",
                       extra_instructions: str = "") -> str:
    """
    Produce a solid, ready-to-edit Markdown document without calling any
    external AI API. Used automatically when OPENAI_API_KEY (or another
    configured provider key) is not set, so the app is fully functional
    with zero configuration.
    """
    today = date.today().isoformat()
    desc = description.strip() or f"{project_name} is a modern software project."
    stack_lines = "\n".join(f"- {s.strip()}" for s in tech_stack.split(",") if s.strip()) or "- Add your technology stack here"
    feature_lines = "\n".join(f"- {f.strip()}" for f in features.split(",") if f.strip()) or "- Add your key features here"

    templates = {
        "README": f"""# {project_name}

> {desc}

## Overview

{desc}

## Features

{feature_lines}

## Tech Stack

{stack_lines}

## Installation

```bash
git clone https://github.com/your-username/{project_name.lower().replace(' ', '-')}.git
cd {project_name.lower().replace(' ', '-')}
pip install -r requirements.txt
```

## Configuration

Copy `.env.example` to `.env` and fill in the required values.

## Usage

```bash
uvicorn app:app --reload
```

## Deployment

### Render
Set the build command to `pip install -r requirements.txt` and the start
command to `uvicorn app:app --host 0.0.0.0 --port $PORT`.

### Railway
Railway auto-detects the `railway.json` configuration in this repository.

## License

Distributed under the MIT License. See `LICENSE` for details.

## Future Improvements

- Add automated tests
- Add CI/CD pipeline
- Expand documentation
""",
        "CHANGELOG": f"""# Changelog

All notable changes to {project_name} are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added
- Initial project scaffolding

## [1.0.0] - {today}

### Added
- First public release of {project_name}

### Changed
- N/A

### Fixed
- N/A

### Removed
- N/A
""",
        "CONTRIBUTING": f"""# Contributing to {project_name}

Thanks for your interest in contributing! This document explains how to
get involved.

## Reporting Bugs

Open an issue with clear reproduction steps, expected vs. actual
behavior, and your environment details.

## Proposing Features

Open an issue tagged `enhancement` describing the problem you're
solving and your proposed approach.

## Development Setup

```bash
git clone https://github.com/your-username/{project_name.lower().replace(' ', '-')}.git
cd {project_name.lower().replace(' ', '-')}
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Coding Style

Follow PEP 8 for Python and keep functions small and well-documented.

## Branch Naming

Use `feature/<short-description>`, `fix/<short-description>`, or
`docs/<short-description>`.

## Commit Messages

Use [Conventional Commits](https://www.conventionalcommits.org/), e.g.
`feat: add markdown table generator`.

## Pull Request Process

1. Fork and branch from `main`.
2. Make your changes with tests where applicable.
3. Open a PR describing the change and linking related issues.
4. Address review feedback.

## Code Review Checklist

- [ ] Code is readable and documented
- [ ] No secrets or credentials committed
- [ ] Tests pass locally
- [ ] Documentation updated if needed
""",
        "LICENSE": f"""# License Recommendation for {project_name}

| License | Permissions | Best for |
|---|---|---|
| MIT | Very permissive, minimal restrictions | Most open-source projects |
| Apache 2.0 | Permissive, includes patent grant | Projects concerned about patents |
| GPL v3 | Copyleft, derivatives must stay open | Projects wanting to keep forks open source |

## Recommendation

For **{project_name}**, the **MIT License** is recommended: it is simple,
widely understood, and encourages adoption while giving you attribution.
""",
        "CODE_OF_CONDUCT": f"""# Code of Conduct

## Our Pledge

We as members, contributors, and leaders of {project_name} pledge to
make participation in our community a harassment-free experience for
everyone.

## Our Standards

Examples of behavior that contributes to a positive environment include
being respectful, welcoming feedback gracefully, and focusing on what is
best for the community.

## Enforcement Responsibilities

Project maintainers are responsible for clarifying standards and will
take appropriate corrective action in response to unacceptable behavior.

## Scope

This Code of Conduct applies within all project spaces and when an
individual is representing the project in public spaces.

## Enforcement

Instances of abusive behavior may be reported to the project team. All
complaints will be reviewed and investigated promptly and fairly.

## Attribution

Adapted from the [Contributor Covenant](https://www.contributor-covenant.org), version 2.1.
""",
        "INSTALL": f"""# Install {project_name}

## Prerequisites

- Python 3.13+
- Git

## Steps

1. Clone the repository.
2. Create and activate a virtual environment.
3. Install dependencies: `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and configure it.
5. Run `uvicorn app:app --reload`.

## Verify

Visit `http://localhost:3003/api/health` - you should see `{{"status": "ok"}}`.
""",
        "INSTRUCTION": f"""# Getting Started with {project_name}

## 1. Install Python

Download Python 3.13+ from python.org and confirm with `python --version`.

## 2. Install Git

Download Git from git-scm.com and confirm with `git --version`.

## 3. Install Visual Studio Code

Download VS Code from code.visualstudio.com.

## 4. Create a Virtual Environment

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\\Scripts\\activate
```

## 5. Install Dependencies

```bash
pip install -r requirements.txt
```

## 6. Set API Keys

Copy `.env.example` to `.env` and add your API keys.

## 7. Run Locally

```bash
uvicorn app:app --reload
```

## 8. Deploy to Render

Create a new Web Service, connect your repo, set the build command to
`pip install -r requirements.txt` and start command to
`uvicorn app:app --host 0.0.0.0 --port $PORT`.

## 9. Deploy to Railway

Create a new project from your repo - Railway will detect `railway.json`
automatically.

## 10. Troubleshooting

- **Port already in use** - stop other processes on that port or change `$PORT`.
- **Missing dependencies** - re-run `pip install -r requirements.txt`.
- **AI generation not working** - confirm `OPENAI_API_KEY` is set in `.env`.
""",
        "PROJECT_REVIEW": f"""# Project Review: {project_name}

## Architecture Review

The project follows a modular FastAPI + SQLite architecture, separating
routing, data access, and AI orchestration into distinct modules.

## Code Quality

Code is organized into single-responsibility modules with type-annotated
Pydantic schemas for request/response validation.

## Security Improvements

- Ensure all secrets live in environment variables, never in source control
- Add rate limiting to AI generation endpoints in production
- Add authentication if deployed beyond personal/demo use

## Performance Improvements

- Add response caching for repeated AI generation requests
- Add database indexes on frequently queried columns (doc_type, title)

## Scalability Suggestions

- Move from SQLite to PostgreSQL for multi-instance deployments
- Introduce a task queue for long-running AI generation jobs

## Future Features

- Real-time collaborative editing
- Version history / diffing between document revisions
- Team workspaces
""",
        "API_DOCUMENTATION": f"""# API Documentation - {project_name}

Base URL: `/api`

## Health

`GET /api/health` - returns `{{"status": "ok"}}`.

## Documents

- `GET /api/documents` - list documents (supports `q`, `doc_type` filters)
- `POST /api/documents` - create a document
- `GET /api/documents/{{id}}` - retrieve one document
- `PUT /api/documents/{{id}}` - update a document
- `DELETE /api/documents/{{id}}` - delete a document

## AI Generation

`POST /api/generate` - generate a document. Body includes `doc_type`,
`project_name`, `description`, `tech_stack`, `features`.

## Templates

- `GET /api/templates`
- `POST /api/templates`

## Export

`POST /api/export/{{format}}` - `format` is one of `md`, `html`, `txt`, `pdf`.
""",
        "ARCHITECTURE": f"""# Architecture - {project_name}

## Overview

{project_name} is a FastAPI backend serving a vanilla-JS single-page
dashboard. SQLite (via SQLAlchemy) persists documents, templates, and
settings.

## Components

- **app.py** - FastAPI routes and application wiring
- **ai_service.py** - AI provider abstraction (OpenAI, with a
  deterministic offline fallback)
- **markdown_generator.py** - prompt building + fallback templates
- **markdown_formatter.py** - TOC, tables, checklists, link validation
- **database.py / models.py** - persistence layer

## Data Flow

Browser -> FastAPI route -> (AI service or formatter) -> SQLAlchemy ->
SQLite -> JSON response -> browser renders/updates the DOM.

## Design Decisions

- SQLite by default for zero-config local/demo use, swappable via
  `DATABASE_URL` for Postgres in production
- AI generation degrades gracefully to template-based generation when no
  API key is configured, so the app is always usable
""",
        "DEPLOYMENT_GUIDE": f"""# Deployment Guide - {project_name}

## Render

1. Create a new **Web Service** from your GitHub repo.
2. Build command: `pip install -r requirements.txt`
3. Start command: `uvicorn app:app --host 0.0.0.0 --port $PORT`
4. Add environment variables from `.env.example`.
5. Deploy and verify `GET /api/health`.

## Railway

1. Create a new project from your GitHub repo.
2. Railway reads `railway.json` automatically for build/start commands.
3. Add environment variables in the Railway dashboard.
4. Deploy and verify `GET /api/health`.
""",
        "USER_GUIDE": f"""# User Guide - {project_name}

## Getting Started

Open the dashboard, choose a document type from **AI Generator**, and
describe your project.

## Main Features

{feature_lines}

## Common Workflows

1. Generate a README from the AI Generator tab.
2. Refine it in the Markdown Editor with live preview.
3. Export it as Markdown, HTML, PDF, or plain text.

## FAQ

**Do I need an API key?** No - without one, {project_name} uses built-in
templates. Add an API key for fully AI-generated content.
""",
        "TECHNICAL_DOCUMENTATION": f"""# Technical Documentation - {project_name}

## System Design

FastAPI application with SQLAlchemy ORM over SQLite, a Jinja2-rendered
shell page, and a vanilla-JS SPA frontend.

## Module Responsibilities

- `ai_service.py` - provider-agnostic AI calls with graceful fallback
- `markdown_generator.py` - prompt templates per document type
- `markdown_formatter.py` - deterministic markdown utilities

## Data Models

See `models.py` for `Document`, `Template`, and `Setting` definitions.

## Notable Engineering Decisions

The AI layer is fully decoupled from routing logic, so additional
providers (Claude, Gemini) can be added in `ai_service.py` without
touching `app.py`.
""",
        "RELEASE_NOTES": f"""# Release Notes - {project_name}

## v1.0.0 - {today}

### Summary

First stable release of {project_name}.

### Highlights

{feature_lines}

### New Features

- AI-assisted document generation
- Live-preview Markdown editor
- Multi-format export (Markdown, HTML, TXT, PDF)

### Bug Fixes

- N/A (initial release)

### Breaking Changes

- N/A (initial release)

### Upgrade Instructions

Not applicable for the first release.
""",
    }

    body = templates.get(doc_type, f"# {project_name}\n\n{desc}\n")
    if extra_instructions:
        body += f"\n---\n_Notes: {extra_instructions}_\n"
    return body


# ---------------------------------------------------------------------------
# GitHub Assistant
# ---------------------------------------------------------------------------
GITHUB_ASSIST_TASKS = [
    "repo_description", "repo_topics", "repo_names", "badges",
    "profile_readme", "release_notes",
]


def build_github_assist_prompt(task: str, project_name: str, description: str,
                                tech_stack: str, version: str) -> str:
    base = (
        f"Project name: {project_name}\n"
        f"Description: {description or 'Not provided - infer a reasonable one.'}\n"
        f"Tech stack: {tech_stack or 'Not specified.'}\n"
        f"Version: {version}\n"
    )
    tasks = {
        "repo_description": "Write a single GitHub repository description (under 160 characters), no period at the end.",
        "repo_topics": "Suggest 8-12 relevant lowercase-hyphenated GitHub topics as a comma-separated list.",
        "repo_names": "Suggest 5 professional, available-sounding GitHub repository name options, one per line, kebab-case.",
        "badges": "Generate a row of 4-6 relevant shields.io Markdown badges (build, license, version, language, stars).",
        "profile_readme": "Write a short GitHub profile README section (2-3 sentences) showcasing this project, suitable for a pinned repo blurb.",
        "release_notes": f"Write concise release notes for version {version}: highlights, new features, fixes.",
    }
    instruction = tasks.get(task, "Provide a short, useful GitHub-related text snippet.")
    return f"{base}\nTask: {instruction}\nReturn only the result, no preamble.\n"


def fallback_github_assist(task: str, project_name: str, description: str,
                            tech_stack: str, version: str) -> str:
    desc = description.strip() or f"{project_name} is a modern software project."
    slug = project_name.lower().replace(" ", "-")

    if task == "repo_description":
        return (desc[:157] + "...") if len(desc) > 160 else desc
    if task == "repo_topics":
        stack_topics = [s.strip().lower().replace(" ", "-") for s in tech_stack.split(",") if s.strip()]
        base_topics = ["open-source", "developer-tools", "automation", slug]
        return ", ".join(dict.fromkeys(base_topics + stack_topics))[:500]
    if task == "repo_names":
        return "\n".join([
            slug, f"{slug}-app", f"{slug}-studio", f"{slug}-toolkit", f"the-{slug}",
        ])
    if task == "badges":
        return (
            f"![License](https://img.shields.io/badge/license-MIT-blue.svg) "
            f"![Version](https://img.shields.io/badge/version-{version}-informational.svg) "
            f"![Build](https://img.shields.io/badge/build-passing-brightgreen.svg) "
            f"![Python](https://img.shields.io/badge/python-3.13-blue.svg)\n"
        )
    if task == "profile_readme":
        return f"**{project_name}** - {desc} Built with {tech_stack or 'a modern stack'}.\n"
    if task == "release_notes":
        today = date.today().isoformat()
        return (
            f"## {project_name} v{version} - {today}\n\n"
            f"### Highlights\n- Initial release of {project_name}\n\n"
            f"### New Features\n- Core functionality shipped\n\n### Fixes\n- N/A\n"
        )
    return f"# {project_name}\n\n{desc}\n"
