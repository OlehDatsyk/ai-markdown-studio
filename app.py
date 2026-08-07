"""
app.py
---------------------------------
AI Markdown Studio - FastAPI application entrypoint.

Wires together the database, AI service, markdown tooling, and the
Jinja2/vanilla-JS frontend into a single deployable ASGI app.

Run locally:    uvicorn app:app --reload
Run in prod:    uvicorn app:app --host 0.0.0.0 --port $PORT
"""

import io
import logging
import os
from contextlib import asynccontextmanager
from typing import Optional

import markdown as md
from dotenv import load_dotenv
from fastapi import FastAPI, Request, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import or_
from sqlalchemy.orm import Session

import ai_service
import markdown_formatter as mdfmt
import models
import schemas
from models import utcnow
from database import get_db, init_db

load_dotenv()

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("ai_markdown_studio")

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------
APP_NAME = os.getenv("APP_NAME", "AI Markdown Studio")
APP_VERSION = "1.0.0"

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    _seed_builtin_templates()
    logger.info("%s v%s started. AI provider: %s (configured: %s)",
                APP_NAME, APP_VERSION, ai_service.AI_PROVIDER, ai_service.provider_configured())
    yield


app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="AI-powered Markdown editor and documentation generator.",
    lifespan=lifespan,
)

allowed_origins = os.getenv("ALLOWED_ORIGINS", "*")
origins = ["*"] if allowed_origins.strip() == "*" else [o.strip() for o in allowed_origins.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

BUILTIN_TEMPLATES = [
    {
        "name": "Minimal README",
        "doc_type": "README",
        "description": "A short, no-frills README skeleton.",
        "content": (
            "# Project Name\n\n> One-line project tagline.\n\n"
            "## Installation\n\n```bash\npip install -r requirements.txt\n```\n\n"
            "## Usage\n\n```bash\npython app.py\n```\n\n## License\n\nMIT\n"
        ),
    },
    {
        "name": "Standard CHANGELOG",
        "doc_type": "CHANGELOG",
        "description": "Keep a Changelog formatted starter.",
        "content": (
            "# Changelog\n\nAll notable changes to this project are documented here.\n\n"
            "## [Unreleased]\n\n### Added\n- \n\n## [1.0.0] - YYYY-MM-DD\n\n"
            "### Added\n- Initial release\n"
        ),
    },
    {
        "name": "Contributor Covenant",
        "doc_type": "CODE_OF_CONDUCT",
        "description": "Standard code of conduct starter.",
        "content": (
            "# Code of Conduct\n\n## Our Pledge\n\nWe pledge to make participation "
            "in our project a harassment-free experience for everyone.\n\n"
            "## Our Standards\n\n- Be respectful\n- Be constructive\n- Be inclusive\n"
        ),
    },
    {
        "name": "API Reference Skeleton",
        "doc_type": "API_DOCUMENTATION",
        "description": "Endpoint-by-endpoint documentation skeleton.",
        "content": (
            "# API Documentation\n\nBase URL: `/api`\n\n"
            "## GET /api/resource\n\nDescription of the endpoint.\n\n"
            "**Response**\n```json\n{\n  \"status\": \"ok\"\n}\n```\n"
        ),
    },
    {
        "name": "Feature Checklist",
        "doc_type": "CUSTOM",
        "description": "A ready-to-use task checklist.",
        "content": "## Tasks\n\n- [ ] Define scope\n- [ ] Build MVP\n- [ ] Write tests\n- [ ] Ship\n",
    },
]


def _seed_builtin_templates():
    from database import SessionLocal
    db = SessionLocal()
    try:
        existing = db.query(models.Template).filter(models.Template.is_builtin == True).count()  # noqa: E712
        if existing == 0:
            for t in BUILTIN_TEMPLATES:
                db.add(models.Template(
                    name=t["name"], doc_type=t["doc_type"],
                    description=t["description"], content=t["content"],
                    is_builtin=True,
                ))
            db.commit()
            logger.info("Seeded %d built-in templates.", len(BUILTIN_TEMPLATES))
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Frontend page routes (Jinja2 shell pages, hydrated by static/js)
# ---------------------------------------------------------------------------
PAGE_CONTEXT = {
    "app_name": APP_NAME,
    "app_version": APP_VERSION,
    "doc_types": schemas.DOC_TYPES,
}


@app.get("/", response_class=HTMLResponse)
def page_landing(request: Request):
    return templates.TemplateResponse("landing.html", {"request": request, **PAGE_CONTEXT})


@app.get("/dashboard", response_class=HTMLResponse)
def page_dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request, **PAGE_CONTEXT, "active": "dashboard"})


@app.get("/editor", response_class=HTMLResponse)
def page_editor(request: Request, doc: Optional[str] = None):
    return templates.TemplateResponse("editor.html", {"request": request, **PAGE_CONTEXT, "active": "editor", "doc_id": doc})


@app.get("/generator", response_class=HTMLResponse)
def page_generator(request: Request):
    return templates.TemplateResponse("generator.html", {"request": request, **PAGE_CONTEXT, "active": "generator"})


@app.get("/templates-library", response_class=HTMLResponse)
def page_templates(request: Request):
    return templates.TemplateResponse("templates_library.html", {"request": request, **PAGE_CONTEXT, "active": "templates"})


@app.get("/history", response_class=HTMLResponse)
def page_history(request: Request):
    return templates.TemplateResponse("history.html", {"request": request, **PAGE_CONTEXT, "active": "history"})


@app.get("/export-center", response_class=HTMLResponse)
def page_export(request: Request):
    return templates.TemplateResponse("export_center.html", {"request": request, **PAGE_CONTEXT, "active": "export"})


@app.get("/settings", response_class=HTMLResponse)
def page_settings(request: Request):
    return templates.TemplateResponse("settings.html", {"request": request, **PAGE_CONTEXT, "active": "settings"})


@app.get("/about", response_class=HTMLResponse)
def page_about(request: Request):
    return templates.TemplateResponse("about.html", {"request": request, **PAGE_CONTEXT, "active": "about"})


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------
@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "app": APP_NAME,
        "version": APP_VERSION,
        "time": utcnow().isoformat(),
        "ai_provider": ai_service.AI_PROVIDER,
        "ai_configured": ai_service.provider_configured(),
    }


# ---------------------------------------------------------------------------
# Documents (History / persistence)
# ---------------------------------------------------------------------------
@app.get("/api/documents", response_model=list[schemas.DocumentOut])
def list_documents(
    q: Optional[str] = Query(default=None, description="Search title/project/content"),
    doc_type: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(models.Document)
    if doc_type and doc_type != "ALL":
        query = query.filter(models.Document.doc_type == doc_type)
    if q:
        like = f"%{q}%"
        query = query.filter(or_(
            models.Document.title.ilike(like),
            models.Document.project_name.ilike(like),
            models.Document.content.ilike(like),
        ))
    docs = query.order_by(models.Document.updated_at.desc()).all()
    return [d.to_dict() for d in docs]


@app.post("/api/documents", response_model=schemas.DocumentOut, status_code=201)
def create_document(payload: schemas.DocumentCreate, db: Session = Depends(get_db)):
    doc = models.Document(**payload.model_dump())
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc.to_dict()


@app.get("/api/documents/{doc_id}", response_model=schemas.DocumentOut)
def get_document(doc_id: str, db: Session = Depends(get_db)):
    doc = db.get(models.Document, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc.to_dict()


@app.put("/api/documents/{doc_id}", response_model=schemas.DocumentOut)
def update_document(doc_id: str, payload: schemas.DocumentUpdate, db: Session = Depends(get_db)):
    doc = db.get(models.Document, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(doc, key, value)
    db.commit()
    db.refresh(doc)
    return doc.to_dict()


@app.delete("/api/documents/{doc_id}", status_code=204)
def delete_document(doc_id: str, db: Session = Depends(get_db)):
    doc = db.get(models.Document, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    db.delete(doc)
    db.commit()
    return None


# ---------------------------------------------------------------------------
# AI generation
# ---------------------------------------------------------------------------
@app.post("/api/generate", response_model=schemas.GenerateResponse)
def generate_document(payload: schemas.GenerateRequest, db: Session = Depends(get_db)):
    try:
        content, ai_generated, provider = ai_service.generate_document(
            doc_type=payload.doc_type,
            project_name=payload.project_name,
            description=payload.description,
            tech_stack=payload.tech_stack,
            features=payload.features,
            tone=payload.tone,
            extra_instructions=payload.extra_instructions,
        )
    except Exception as exc:  # noqa: BLE001
        logger.exception("Generation failed")
        raise HTTPException(status_code=502, detail=f"Generation failed: {exc}") from exc

    document_id = None
    if payload.save:
        doc = models.Document(
            title=f"{payload.project_name} - {payload.doc_type}",
            project_name=payload.project_name,
            doc_type=payload.doc_type,
            content=content,
            is_ai_generated=ai_generated,
        )
        db.add(doc)
        db.commit()
        db.refresh(doc)
        document_id = doc.id

    return schemas.GenerateResponse(
        content=content, doc_type=payload.doc_type, ai_generated=ai_generated,
        document_id=document_id, provider=provider,
    )


@app.post("/api/github-assist")
def github_assist(payload: schemas.GithubAssistRequest):
    try:
        result = ai_service.github_assist(
            task=payload.task,
            project_name=payload.project_name,
            description=payload.description or "",
            tech_stack=payload.tech_stack or "",
            version=payload.version or "1.0.0",
        )
    except Exception as exc:  # noqa: BLE001
        logger.exception("GitHub assist failed")
        raise HTTPException(status_code=502, detail=f"GitHub assist failed: {exc}") from exc
    return {"task": payload.task, "result": result}


# ---------------------------------------------------------------------------
# Markdown tools
# ---------------------------------------------------------------------------
@app.post("/api/tools/toc")
def tool_toc(payload: schemas.TocRequest):
    return {"result": mdfmt.generate_toc(payload.content)}


@app.post("/api/tools/table")
def tool_table(payload: schemas.TableRequest):
    return {"result": mdfmt.generate_table(payload.headers, payload.rows, payload.alignment)}


@app.post("/api/tools/checklist")
def tool_checklist(payload: schemas.ChecklistRequest):
    return {"result": mdfmt.generate_checklist(payload.items, payload.checked)}


@app.post("/api/tools/codeblock")
def tool_codeblock(payload: schemas.CodeBlockRequest):
    return {"result": mdfmt.generate_code_block(payload.language, payload.code)}


@app.post("/api/tools/badges")
def tool_badges(payload: schemas.BadgesRequest):
    return {"result": mdfmt.generate_badges(payload.project_name, payload.license_name)}


@app.post("/api/tools/emoji")
def tool_emoji(payload: schemas.TocRequest):
    return {"result": mdfmt.insert_emoji(payload.content)}


@app.post("/api/tools/validate-links")
def tool_validate_links(payload: schemas.LinkValidationRequest):
    return mdfmt.validate_links(payload.content)


@app.post("/api/tools/stats")
def tool_stats(payload: schemas.TocRequest):
    return {
        "words": mdfmt.word_count(payload.content),
        "characters": mdfmt.char_count(payload.content),
    }


@app.post("/api/preview")
def render_preview(payload: schemas.TocRequest):
    """Render Markdown to sanitized-ish HTML for the live preview pane."""
    html = md.markdown(
        payload.content or "",
        extensions=["fenced_code", "tables", "toc", "sane_lists", "codehilite", "nl2br"],
        extension_configs={"codehilite": {"guess_lang": False}},
    )
    return {"html": html}


# ---------------------------------------------------------------------------
# Templates library
# ---------------------------------------------------------------------------
@app.get("/api/templates", response_model=list[schemas.TemplateOut])
def list_templates(doc_type: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(models.Template)
    if doc_type and doc_type != "ALL":
        query = query.filter(models.Template.doc_type == doc_type)
    items = query.order_by(models.Template.is_builtin.desc(), models.Template.created_at.desc()).all()
    return [t.to_dict() for t in items]


@app.post("/api/templates", response_model=schemas.TemplateOut, status_code=201)
def create_template(payload: schemas.TemplateCreate, db: Session = Depends(get_db)):
    tpl = models.Template(**payload.model_dump(), is_builtin=False)
    db.add(tpl)
    db.commit()
    db.refresh(tpl)
    return tpl.to_dict()


@app.delete("/api/templates/{template_id}", status_code=204)
def delete_template(template_id: str, db: Session = Depends(get_db)):
    tpl = db.get(models.Template, template_id)
    if not tpl:
        raise HTTPException(status_code=404, detail="Template not found")
    if tpl.is_builtin:
        raise HTTPException(status_code=400, detail="Built-in templates cannot be deleted")
    db.delete(tpl)
    db.commit()
    return None


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
@app.get("/api/settings")
def get_settings(db: Session = Depends(get_db)):
    rows = db.query(models.Setting).all()
    return {r.key: r.value for r in rows}


@app.put("/api/settings")
def update_setting(payload: schemas.SettingUpdate, db: Session = Depends(get_db)):
    row = db.get(models.Setting, payload.key)
    if row:
        row.value = payload.value
    else:
        row = models.Setting(key=payload.key, value=payload.value)
        db.add(row)
    db.commit()
    return {"key": payload.key, "value": payload.value}


# ---------------------------------------------------------------------------
# Export center
# ---------------------------------------------------------------------------
def _safe_filename(title: str) -> str:
    keep = "".join(c if c.isalnum() or c in (" ", "-", "_") else "" for c in title)
    return keep.strip().replace(" ", "_") or "document"


@app.get("/api/export/{fmt}")
def export_document(fmt: str, doc_id: str, db: Session = Depends(get_db)):
    doc = db.get(models.Document, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    filename = _safe_filename(doc.title)
    fmt = fmt.lower()

    if fmt == "md":
        buf = io.BytesIO(doc.content.encode("utf-8"))
        return StreamingResponse(
            buf, media_type="text/markdown",
            headers={"Content-Disposition": f'attachment; filename="{filename}.md"'},
        )

    if fmt == "txt":
        buf = io.BytesIO(doc.content.encode("utf-8"))
        return StreamingResponse(
            buf, media_type="text/plain",
            headers={"Content-Disposition": f'attachment; filename="{filename}.txt"'},
        )

    if fmt == "html":
        body = md.markdown(doc.content, extensions=["fenced_code", "tables", "toc", "sane_lists"])
        html_doc = templates.get_template("export_shell.html").render(title=doc.title, body=body)
        buf = io.BytesIO(html_doc.encode("utf-8"))
        return StreamingResponse(
            buf, media_type="text/html",
            headers={"Content-Disposition": f'attachment; filename="{filename}.html"'},
        )

    if fmt == "pdf":
        try:
            from xhtml2pdf import pisa
        except ImportError as exc:
            raise HTTPException(status_code=500, detail="PDF export requires xhtml2pdf to be installed") from exc

        body = md.markdown(doc.content, extensions=["fenced_code", "tables", "sane_lists"])
        html_doc = templates.get_template("export_shell.html").render(title=doc.title, body=body)
        pdf_buf = io.BytesIO()
        result = pisa.CreatePDF(io.StringIO(html_doc), dest=pdf_buf)
        if result.err:
            raise HTTPException(status_code=500, detail="PDF generation failed")
        pdf_buf.seek(0)
        return StreamingResponse(
            pdf_buf, media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{filename}.pdf"'},
        )

    raise HTTPException(status_code=400, detail="Unsupported export format. Use md, txt, html, or pdf.")


# ---------------------------------------------------------------------------
# Local dev entrypoint
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host=os.getenv("HOST", "0.0.0.0"), port=int(os.getenv("PORT", 3003)), reload=True)
