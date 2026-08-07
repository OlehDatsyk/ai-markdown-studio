# PROJECT_REVIEW.md - AI Markdown Studio

An honest review of the codebase as delivered, written for the repository maintainer. This document does not modify any code - it records findings and recommendations only.

---

## Architecture Review

The project follows a clean, modular layout: routing (`app.py`), persistence (`database.py` / `models.py`), API contracts (`schemas.py`), and AI orchestration (`ai_service.py` / `markdown_generator.py`) are each single-responsibility modules. The AI layer is fully decoupled from the web layer - `app.py` never imports an AI SDK directly - which makes it straightforward to add providers or swap the offline fallback strategy without touching routes.

The frontend intentionally avoids a build step (no bundler, no framework): each page is a Jinja2 shell plus one page-specific JS file, sharing a common `API` client and toast system from `app.js`. This keeps the repository easy to read end-to-end but means there is some duplication of DOM-rendering patterns (e.g. the document-row template appears in `dashboard.js`, `history.js`, and `export.js`). Acceptable for this project's size; would be worth extracting into a shared render helper if the page count grows further.

**Rating: solid for a small-to-medium single-instance deployment.**

## Code Quality

- Consistent use of type-annotated Pydantic schemas for every request/response boundary.
- SQLAlchemy models use a `@validates` hook to keep `word_count`/`char_count` in sync automatically - a nice touch that avoids stale derived data.
- Error handling is present at the API boundary (`HTTPException` with meaningful status codes) and AI calls are wrapped in `try/except` with logging, never allowed to crash a request.
- Frontend JS has no framework-level type safety; runtime errors would surface as console errors rather than build-time failures. Acceptable given project scope.
- Docstrings are present on every backend module and explain *why*, not just *what* - useful for onboarding.

## Security Improvements

- **No authentication is implemented.** Every document, template, and setting in a deployment is accessible to anyone with the URL. This is appropriate for a personal or demo deployment but **must** be addressed (e.g. session auth, API keys, or a reverse-proxy auth layer) before any multi-user or public production use.
- Secrets are correctly kept out of source control via `.env` + `.gitignore`, with `.env.example` documenting every variable without real values.
- CORS defaults to `*` for ease of local development - tighten `ALLOWED_ORIGINS` to your real frontend origin(s) in production.
- No rate limiting on `/api/generate` - a public deployment with a real API key configured could be used to exhaust your AI provider quota. Recommend adding request throttling (e.g. `slowapi`) before exposing this publicly with a paid key attached.
- Markdown-to-HTML rendering (`/api/preview`, HTML export) does not run output through an HTML sanitizer. Since content originates from the same trusted user/session (no multi-tenant untrusted input yet), this is low-risk today, but becomes a stored-XSS concern the moment the app supports multiple untrusted users. Recommend adding `bleach` or an equivalent sanitizer to the preview/export pipeline before multi-user launch.

## Performance Improvements

- AI generation is synchronous and blocks the request thread for the duration of the provider call. For a single-instance deployment this is fine; under load, move long-running generation to a background task queue (e.g. `arq`, Celery, or FastAPI `BackgroundTasks` + polling).
- No caching layer for repeated identical generation requests - low priority given how cheap the offline fallback is, but worth adding if AI costs become a concern.
- SQLite has no connection pooling concerns at this scale; index `documents.doc_type` and `documents.updated_at` if the document count grows into the tens of thousands, since `list_documents` sorts by `updated_at` on every request.

## Scalability Suggestions

- **Move from SQLite to PostgreSQL** for any deployment with more than one running instance (SQLite is single-writer and file-based, which doesn't work across multiple Render/Railway instances). `DATABASE_URL` already supports this with no code changes - just point it at a Postgres connection string and add `psycopg[binary]` to `requirements.txt`.
- Introduce a task queue for AI generation if usage grows, so the web process stays responsive under concurrent generation requests.
- Consider splitting the static frontend to a CDN if traffic grows significantly - currently served directly by FastAPI's `StaticFiles`, which is fine at small-to-medium scale.

## Future Features

- User accounts and per-user document ownership/sharing
- Real-time collaborative editing (e.g. via WebSockets + operational transforms or CRDTs)
- Version history and diffing between saved revisions of the same document
- Team workspaces with shared template libraries
- A background job queue with generation progress streamed to the client
- Bulk export (zip of multiple documents at once)
- Webhook integration to push generated docs directly to a GitHub repository

---

**Summary:** the codebase is well-organized, fully functional, and ready for personal or small-team use today. The primary gap before any public multi-user deployment is authentication and output sanitization - both called out above with concrete next steps.
