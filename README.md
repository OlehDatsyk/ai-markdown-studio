# AI Markdown Studio

> **Live demo:** [ai-markdown-studio.onrender.com](https://ai-markdown-studio.onrender.com) · **Repository:** [OlehDatsyk/ai-markdown-studio](https://github.com/OlehDatsyk/ai-markdown-studio)
>
> Hosted on Render's free plan, so the first visit after a quiet spell can take up to a minute while the service wakes up.

> An AI-powered Markdown editor and documentation generator - write, generate, and export professional, GitHub-ready docs in one place.

![License](https://img.shields.io/badge/license-MIT-blue.svg) ![Python](https://img.shields.io/badge/python-3.13-blue.svg) ![FastAPI](https://img.shields.io/badge/backend-FastAPI-009688.svg) ![Status](https://img.shields.io/badge/status-production--ready-brightgreen.svg)

---

## Overview

**AI Markdown Studio** helps developers, students, and teams produce professional Markdown documentation - READMEs, changelogs, architecture docs, deployment guides, and more - without starting from a blank page. It combines a full live-preview Markdown editor with an AI generation layer that understands 14 distinct document types, each following its own GitHub best-practice structure.

The app works **fully offline out of the box**: if no AI provider key is configured, it falls back to deterministic, professionally-structured templates, so every feature remains usable with zero configuration. Add an OpenAI (or Anthropic/Gemini) API key at any time to switch on AI-written content.

## Features

- **Markdown Editor** - live preview, syntax-aware toolbar, word/character/line counts, cursor position, find & replace, undo/redo, fullscreen focus mode, autosave
- **AI Generator** - generate README, CHANGELOG, CONTRIBUTING, LICENSE guidance, CODE_OF_CONDUCT, INSTALL, INSTRUCTION, PROJECT_REVIEW, API_DOCUMENTATION, ARCHITECTURE, DEPLOYMENT_GUIDE, USER_GUIDE, TECHNICAL_DOCUMENTATION, RELEASE_NOTES, or a CUSTOM doc
- **GitHub Assistant** - repo descriptions, topic suggestions, name ideas, badges, profile README blurbs, and release notes
- **Markdown Tools** - table of contents generator, table generator, checklist generator, code block wrapper, badge generator, emoji shortcode inserter, and an offline link validator
- **Template Library** - built-in starter templates plus your own saved templates
- **Document History** - every document is searchable by project, title, keyword, or type
- **Export Center** - download any document as Markdown, HTML, plain text, or PDF
- **Dashboard** - at-a-glance stats and quick actions
- **Settings** - theme (dark/light), AI provider status, editor defaults
- **Dark / light mode**, fully responsive layout

## Technology Stack

**Backend:** Python 3.13, FastAPI, Uvicorn, SQLAlchemy, SQLite, Pydantic, Jinja2, python-dotenv, `markdown`, `xhtml2pdf`
**Frontend:** HTML5, CSS3 (custom design system, no framework), Vanilla JavaScript
**AI:** OpenAI Responses/Chat Completions API by default, with optional Anthropic Claude and Google Gemini support

## Architecture

```
Browser (vanilla JS SPA-style pages)
        │  fetch() -> JSON
        ▼
FastAPI routes (app.py)
        │
        ├── ai_service.py ──► OpenAI / Anthropic / Gemini (or offline fallback)
        │        └── markdown_generator.py (prompts + fallback templates)
        │
        ├── markdown_formatter.py (TOC, tables, checklists, link validation)
        │
        └── SQLAlchemy models (models.py) ──► SQLite (database.py)
```

See [`ARCHITECTURE.md`](ARCHITECTURE.md) for the full breakdown.

## Project Structure

```
ai-markdown-studio/
├── app.py # FastAPI app, all routes
├── database.py # SQLAlchemy engine/session
├── models.py # ORM models (Document, Template, Setting)
├── schemas.py # Pydantic request/response models
├── ai_service.py # AI provider abstraction + fallback
├── markdown_generator.py # Prompt builders + offline templates
├── markdown_formatter.py # TOC/table/checklist/link tools
├── templates/ # Jinja2 page templates
├── static/css/styles.css # Design system
├── static/js/ # Page-specific frontend logic
├── requirements.txt
├── Dockerfile
├── render.yaml
├── railway.json
├── Start App.bat # Windows one-click launcher
├── Start App (Mac).command # macOS one-click launcher
├── .env.example
└── docs: README.md, INSTRUCTION.md, API_DOCUMENTATION.md,
         ARCHITECTURE.md, PROJECT_REVIEW.md
```

## Installation

```bash
git clone https://github.com/your-username/ai-markdown-studio.git
cd ai-markdown-studio
python -m venv venv
source venv/bin/activate # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app:app --reload
```

Visit **http://localhost:3003**. For a fully guided setup, see [`INSTRUCTION.md`](INSTRUCTION.md), or just double-click **`Start App.bat`** (Windows) / **`Start App (Mac).command`** (macOS).

## Configuration

All configuration lives in environment variables - see [`.env.example`](.env.example) for the full list. Copy it to `.env` and fill in what you need; nothing is required to run the app, since AI generation gracefully falls back to offline templates.

### Environment Variables

| Variable | Description | Default |
|---|---|---|
| `APP_NAME` | Display name of the app | `AI Markdown Studio` |
| `APP_ENV` | `development` or `production` | `development` |
| `SECRET_KEY` | Random secret for the app instance | _(none - set your own)_ |
| `HOST` / `PORT` | Bind address | `0.0.0.0` / `3003` |
| `DATABASE_URL` | SQLAlchemy database URL | `sqlite:///./data/markdown_studio.db` |
| `AI_PROVIDER` | `openai`, `anthropic`, or `gemini` | `openai` |
| `OPENAI_API_KEY` | OpenAI API key | _(empty - offline fallback)_ |
| `OPENAI_MODEL` | OpenAI model name | `gpt-4o-mini` |
| `ANTHROPIC_API_KEY` | Anthropic API key (optional) | _(empty)_ |
| `ANTHROPIC_MODEL` | Anthropic model name | `claude-sonnet-4-6` |
| `GEMINI_API_KEY` | Google Gemini API key (optional) | _(empty)_ |
| `GEMINI_MODEL` | Gemini model name | `gemini-1.5-flash` |
| `ALLOWED_ORIGINS` | Comma-separated CORS origins, or `*` | `*` |

## Deployment

### Render

1. Push this repository to GitHub.
2. In Render, choose **New -> Blueprint** and point it at this repo - `render.yaml` configures everything automatically. Or create a **Web Service** manually with:
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn app:app --host 0.0.0.0 --port $PORT`
3. Add your API keys as environment variables in the Render dashboard.
4. Verify the deploy with `GET /api/health`.

### Railway

1. Push this repository to GitHub.
2. In Railway, choose **New Project -> Deploy from GitHub repo**. `railway.json` is detected automatically.
3. Add environment variables in the Railway dashboard.
4. Verify the deploy with `GET /api/health`.

Full step-by-step walkthroughs for both platforms are in [`INSTRUCTION.md`](INSTRUCTION.md).

## API

See [`API_DOCUMENTATION.md`](API_DOCUMENTATION.md) for the full REST API reference.

## License

Distributed under the MIT License. See [`LICENSE`](LICENSE) for details.

## Future Improvements

- User accounts and multi-tenant document ownership
- Real-time collaborative editing
- Version history / diffing between document revisions
- PostgreSQL support for multi-instance production deployments
- Rate limiting and request quotas on AI generation endpoints
