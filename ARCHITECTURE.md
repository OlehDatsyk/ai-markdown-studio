# ARCHITECTURE.md - AI Markdown Studio

## 1. Overview

AI Markdown Studio is a server-rendered, JS-hydrated web application: FastAPI serves Jinja2 page shells plus a JSON REST API; vanilla JavaScript hydrates each page and talks to that API. SQLite (via SQLAlchemy) persists documents, templates, and settings. AI generation is isolated behind a single provider-agnostic module so it can degrade gracefully to offline templates.

```
┌──────────────────────────┐
│        Browser           │
│  Jinja2 page + static JS │
└─────────────┬─────────────┘
              │ fetch() -> JSON over HTTP
┌─────────────▼─────────────┐
│        FastAPI app         │
│         (app.py)           │
├──────────────┬──────────────┤
│  Page routes │  /api routes │
└──────────────┴──────┬───────┘
                       │
        ┌──────────────┼───────────────┐
        ▼              ▼               ▼
 ai_service.py  markdown_formatter.py  models.py
        │                              │
        ▼                              ▼
markdown_generator.py           SQLAlchemy -> SQLite
        │
        ▼
 OpenAI / Anthropic / Gemini
 (or offline fallback template)
```

## 2. Component Responsibilities

| Module | Responsibility |
|---|---|
| `app.py` | FastAPI application: page routes, REST API routes, startup hooks (DB init, template seeding), export streaming |
| `database.py` | SQLAlchemy engine/session factory, `get_db()` dependency, `init_db()` |
| `models.py` | ORM models: `Document`, `Template`, `Setting` |
| `schemas.py` | Pydantic request/response models - the API's public contract, decoupled from the DB schema |
| `ai_service.py` | Provider-agnostic AI calls (OpenAI/Anthropic/Gemini); graceful fallback to `markdown_generator.fallback_generate()` on missing keys or provider errors |
| `markdown_generator.py` | Per-document-type prompt construction (`build_prompt`) and deterministic offline templates (`fallback_generate`); GitHub Assistant prompts/fallbacks |
| `markdown_formatter.py` | Non-AI Markdown utilities: TOC, tables, checklists, code blocks, badges, emoji shortcodes, link validation, word/char counts |
| `templates/*.html` | Jinja2 page shells (server-rendered layout + static content); all dynamic data is fetched client-side |
| `static/js/*.js` | Per-page frontend logic; `app.js` holds the shared `API` client, toast system, and formatting helpers |
| `static/css/styles.css` | The entire design system (tokens, components, layout) - no CSS framework dependency |

## 3. Data Flow

**AI generation:**
`generator.html` form -> `POST /api/generate` -> `ai_service.generate_document()` -> provider call (or fallback) -> `Document` row persisted -> JSON response -> client renders Markdown via `POST /api/preview` and shows a save link into the editor.

**Editing:**
`editor.html` loads a document by id (`GET /api/documents/{id}`) -> textarea edits trigger a debounced `POST /api/preview` for the live-preview pane and a debounced `PUT /api/documents/{id}` for autosave.

**Export:**
`export_center.html` lets the user pick a saved document, then hits `GET /api/export/{format}?doc_id=...`, which renders the stored Markdown to the target format server-side and streams it as a file download.

## 4. Database Schema

### `documents`
| Column | Type | Notes |
|---|---|---|
| `id` | string(32) PK | UUID hex |
| `title` | string(255) | |
| `project_name` | string(255) | |
| `doc_type` | string(64) | one of the 15 supported types |
| `content` | text | the Markdown source |
| `word_count`, `char_count` | integer | recomputed automatically on write via a SQLAlchemy validator |
| `is_ai_generated` | boolean | |
| `created_at`, `updated_at` | datetime | |

### `templates`
| Column | Type | Notes |
|---|---|---|
| `id` | string(32) PK | |
| `name`, `doc_type`, `description`, `content` | | |
| `is_builtin` | boolean | built-ins are seeded on startup and cannot be deleted |
| `created_at` | datetime | |

### `settings`
| Column | Type | Notes |
|---|---|---|
| `key` | string(128) PK | |
| `value` | text | simple key/value store, e.g. `default_tone` |

## 5. Design Decisions & Trade-offs

- **SQLite by default** - zero external infrastructure for local use, demos, and small deployments. `DATABASE_URL` is a standard SQLAlchemy URL, so swapping to Postgres for multi-instance production deployments requires no code changes, only a URL and driver (`psycopg`) change.
- **Offline-first AI layer** - every AI-backed endpoint has a deterministic fallback, so the product is always demoable and never hard-fails a user's workflow due to billing, rate limits, or a missing key.
- **Server-rendered shells + client-fetched data** - pages load instantly (no client-side router/bundler), while all dynamic content is fetched via a small, consistent `API` JS client, keeping the frontend dependency-free and easy to audit.
- **Provider abstraction lives in one file** - adding a fourth AI provider means adding one `_call_x()` function and one `elif` branch in `ai_service.py`; no other module needs to change.
- **Single SQLite file with a mountable disk** - on Render, a persistent disk (`render.yaml`) keeps `data/markdown_studio.db` across deploys; on Railway, attach a volume the same way if persistence across redeploys is required (ephemeral filesystem otherwise).

## 6. Known Limitations (see also `PROJECT_REVIEW.md`)

- No authentication - all documents in a given deployment are visible to anyone with the URL. Suitable for personal/demo use; add auth before multi-user production use.
- SQLite is single-writer; under heavy concurrent write load, move to Postgres.
- AI generation is synchronous - long generations block the request/response cycle rather than using a background task queue.
