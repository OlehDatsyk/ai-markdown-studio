# API Documentation - AI Markdown Studio

Base URL (local): `http://localhost:3003/api`
All request/response bodies are JSON unless noted otherwise.

---

## Health

### `GET /api/health`

Returns application and AI-provider status. Used as the health-check endpoint for Render and Railway.

**Response `200`**
```json
{
  "status": "ok",
  "app": "AI Markdown Studio",
  "version": "1.0.0",
  "time": "2026-08-05T18:24:36.718183",
  "ai_provider": "openai",
  "ai_configured": false
}
```

---

## Documents

The `documents` resource backs both the Markdown Editor's autosave and the Document History / search feature.

### `GET /api/documents`

List documents, optionally filtered.

**Query params**
| Param | Type | Description |
|---|---|---|
| `q` | string | Full-text search across title, project name, and content |
| `doc_type` | string | Filter by one of the document types below, or `ALL` |

**Response `200`** - array of `Document` objects (see schema below).

### `POST /api/documents`

Create a new document.

**Body**
```json
{
  "title": "Untitled Document",
  "project_name": "",
  "doc_type": "CUSTOM",
  "content": "",
  "is_ai_generated": false
}
```
**Response `201`** - the created `Document`.

### `GET /api/documents/{id}`

Retrieve a single document. **404** if not found.

### `PUT /api/documents/{id}`

Partially update a document (any subset of `title`, `project_name`, `doc_type`, `content`).

### `DELETE /api/documents/{id}`

Delete a document. **204** on success, **404** if not found.

#### `Document` schema
```json
{
  "id": "8fa11d22e48c46e99a1f49810ddea197",
  "title": "TaskFlow API - README",
  "project_name": "TaskFlow API",
  "doc_type": "README",
  "content": "# TaskFlow API\n...",
  "word_count": 142,
  "char_count": 981,
  "is_ai_generated": true,
  "created_at": "2026-08-05T18:24:36.000000",
  "updated_at": "2026-08-05T18:24:36.000000"
}
```

---

## AI Generation

### `POST /api/generate`

Generate a Markdown document from project details. Uses the configured AI provider if available; otherwise falls back to a deterministic offline template - this endpoint never fails purely due to a missing API key.

**Body**
```json
{
  "doc_type": "README",
  "project_name": "TaskFlow API",
  "description": "A lightweight task-queue service.",
  "tech_stack": "FastAPI, Redis",
  "features": "Priority queues, Retry with backoff",
  "tone": "professional",
  "extra_instructions": "",
  "save": true
}
```

`doc_type` must be one of:
`README`, `CHANGELOG`, `CONTRIBUTING`, `LICENSE`, `CODE_OF_CONDUCT`, `INSTALL`, `INSTRUCTION`, `PROJECT_REVIEW`, `API_DOCUMENTATION`, `ARCHITECTURE`, `DEPLOYMENT_GUIDE`, `USER_GUIDE`, `TECHNICAL_DOCUMENTATION`, `RELEASE_NOTES`, `CUSTOM`

**Response `200`**
```json
{
  "content": "# TaskFlow API\n...",
  "doc_type": "README",
  "ai_generated": false,
  "document_id": "8fa11d22e48c46e99a1f49810ddea197",
  "provider": "offline-template"
}
```

**Errors:** `502` if the AI provider call fails unexpectedly (rare - most failures degrade to the offline template instead).

### `POST /api/github-assist`

Generate GitHub-specific text snippets.

**Body**
```json
{
  "task": "repo_topics",
  "project_name": "TaskFlow API",
  "description": "A lightweight task-queue service.",
  "tech_stack": "FastAPI, Redis",
  "version": "1.0.0"
}
```

`task` is one of: `repo_description`, `repo_topics`, `repo_names`, `badges`, `profile_readme`, `release_notes`

**Response `200`**
```json
{ "task": "repo_topics", "result": "open-source, developer-tools, automation, taskflow-api, fastapi, redis" }
```

---

## Markdown Tools

Deterministic, non-AI utilities - always available, no API key required.

| Endpoint | Body | Result |
|---|---|---|
| `POST /api/tools/toc` | `{ "content": "..." }` | `{ "result": "## Table of Contents\n..." }` |
| `POST /api/tools/table` | `{ "headers": [...], "rows": [[...]], "alignment": "left" }` | `{ "result": "\| ... \|" }` |
| `POST /api/tools/checklist` | `{ "items": [...], "checked": [...] }` | `{ "result": "- [ ] ..." }` |
| `POST /api/tools/codeblock` | `{ "language": "bash", "code": "..." }` | `{ "result": "```bash\n...\n```" }` |
| `POST /api/tools/badges` | `{ "project_name": "X", "license_name": "MIT" }` | `{ "result": "![License]..." }` |
| `POST /api/tools/emoji` | `{ "content": "Ship it :rocket:" }` | `{ "result": "Ship it 🚀" }` |
| `POST /api/tools/validate-links` | `{ "content": "..." }` | link validation summary (see below) |
| `POST /api/tools/stats` | `{ "content": "..." }` | `{ "words": N, "characters": N }` |

**Link validation response**
```json
{
  "total_links": 3,
  "valid_links": 2,
  "flagged_links": 1,
  "links": [
    { "text": "docs", "url": "", "valid": false, "issues": ["Empty URL"] }
  ]
}
```

### `POST /api/preview`

Renders Markdown to HTML for the editor's live preview pane and export previews.

**Body:** `{ "content": "# Hello" }`
**Response:** `{ "html": "<h1 id=\"hello\">Hello</h1>" }`

---

## Templates

### `GET /api/templates`

List templates. Optional `doc_type` query param filters by type.

### `POST /api/templates`

Create a custom template.
```json
{ "name": "My starter", "doc_type": "README", "description": "...", "content": "# ..." }
```

### `DELETE /api/templates/{id}`

Delete a custom template. Built-in templates cannot be deleted (`400`).

---

## Settings

### `GET /api/settings`

Returns all stored key/value settings, e.g. `{ "default_tone": "friendly" }`.

### `PUT /api/settings`

Upsert a single setting: `{ "key": "default_tone", "value": "friendly" }`.

---

## Export

### `GET /api/export/{format}?doc_id={id}`

Streams the document as a downloadable file. `format` is one of `md`, `txt`, `html`, `pdf`.

- `md` -> `text/markdown`
- `txt` -> `text/plain`
- `html` -> `text/html` (wrapped in a print-friendly shell)
- `pdf` -> `application/pdf` (rendered via `xhtml2pdf`)

**Errors:** `404` if the document doesn't exist, `400` for an unsupported format.

---

## Error format

All errors follow FastAPI's standard shape:
```json
{ "detail": "Document not found" }
```
