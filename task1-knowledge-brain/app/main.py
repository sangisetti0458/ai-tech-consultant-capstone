from contextlib import asynccontextmanager
from datetime import datetime, timezone

from dotenv import load_dotenv
load_dotenv()

from fastapi import (
    FastAPI,
    BackgroundTasks,
    Depends,
    HTTPException,
    Query,
)
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import init_db, get_db
from app.models import Escalation

from app.ingestion.sitemap import (
    fetch_sitemap,
    fetch_sitemap_manifest,
)
from app.ingestion.downloader import ArticleDownloader

from app.services.answer_service import answer_question
from app.services.article_service import (
    get_article,
    list_articles,
    save_article,
)
from app.services.batch_ingestion import ingest_batch
from app.services.sitemap_service import sync_sitemap_manifest
from app.services.indexing_service import (
    index_all_articles,
    index_article,
)
from app.services.search_service import search_knowledge

from app.services.full_ingestion import (
    JOBS,
    create_ingestion_job,
    run_full_ingestion,
)

from app.services.scheduler import start_scheduler, stop_scheduler

from app.services.indexing_service import index_expert_answer

from fastapi.middleware.cors import CORSMiddleware



@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    start_scheduler()

    try:
        yield
    finally:
        stop_scheduler()


app = FastAPI(
    title="AI Tech Consultant - Knowledge Brain",
    description="API for product knowledge retrieval and AI-powered answers.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -----------------------------
# Request schemas
# -----------------------------

class EscalationCreate(BaseModel):
    question: str = Field(min_length=3, max_length=5000)


class EscalationResolve(BaseModel):
    expert_answer: str = Field(min_length=3, max_length=10000)
    expert_name: str = Field(min_length=2, max_length=200)


# -----------------------------
# General endpoints
# -----------------------------

@app.get("/", tags=["General"])
async def root():
    return {
        "message": "AI Tech Consultant Knowledge Brain API",
        "version": "0.1.0",
        "status": "running",
    }


@app.get("/health", tags=["General"])
async def health_check():
    return {
        "status": "healthy",
        "service": "knowledge-brain",
    }


@app.get("/api/v1/info", tags=["General"])
async def get_info():
    return {
        "service": "Knowledge Brain",
        "description": "Shared knowledge service for the AI Tech Consultant.",
        "features": [
            "Knowledge ingestion",
            "Document retrieval",
            "Grounded question answering",
            "Source citations",
            "Human escalation",
            "Expert answer feedback",
        ],
        "current_stage": "Knowledge Brain",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


# -----------------------------
# Sitemap endpoints
# -----------------------------

@app.post("/api/v1/ingestion/sitemap", tags=["Ingestion"])
async def discover_sitemap_urls():
    urls = await fetch_sitemap()

    return {
        "status": "completed",
        "source": "Brilliant Directories Solution Center",
        "total_urls": len(urls),
        "urls": urls,
    }


@app.post("/api/v1/ingestion/sitemap/sync", tags=["Ingestion"])
async def sync_sitemap(db: Session = Depends(get_db)):
    try:
        manifest = await fetch_sitemap_manifest()

        if not manifest:
            raise HTTPException(
                status_code=502,
                detail="Sitemap returned no valid URLs. Existing records were not changed.",
            )

        result = sync_sitemap_manifest(db, manifest)

        return {
            "message": "Sitemap synchronized successfully",
            "results": result,
        }

    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Sitemap synchronization failed.",
        ) from exc


@app.post("/api/v1/ingestion/test-articles", tags=["Ingestion"])
async def test_article_download():
    urls = [
        "https://support.brilliantdirectories.com/support/solutions/12000001358",
    ]

    downloader = ArticleDownloader()
    articles = await downloader.download_many(urls)

    return {
        "status": "completed",
        "requested": len(urls),
        "successful": len(articles),
        "articles": articles,
    }


@app.post("/api/v1/articles/ingest", tags=["Articles"])
async def ingest_article(db: Session = Depends(get_db)):
    urls = [
        "https://support.brilliantdirectories.com/support/solutions/12000001358",
    ]

    downloader = ArticleDownloader()
    articles = await downloader.download_many(urls)

    if not articles:
        raise HTTPException(
            status_code=502,
            detail="Unable to download a valid article.",
        )

    result = save_article(db, articles[0])

    return {
        "status": "saved",
        "article": result,
    }


@app.post("/api/v1/ingestion/batch", tags=["Ingestion"])
async def run_batch_ingestion(
    batch_size: int = Query(default=5, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    urls = await fetch_sitemap()

    if not urls:
        raise HTTPException(
            status_code=502,
            detail="No valid URLs were discovered.",
        )

    selected_urls = urls[offset:offset + batch_size]

    results = await ingest_batch(
        db=db,
        urls=selected_urls,
    )

    return {
        "status": "completed",
        "source": "Brilliant Directories Solution Center",
        **results,
    }


@app.post("/api/v1/ingestion/full", tags=["Ingestion"])
async def start_full_ingestion(
    background_tasks: BackgroundTasks,
):
    active = any(
        job["status"] in ("queued", "running")
        for job in JOBS.values()
    )

    if active:
        raise HTTPException(
            status_code=409,
            detail="An ingestion job is already running.",
        )

    job_id = create_ingestion_job()
    background_tasks.add_task(run_full_ingestion, job_id)

    return {
        "message": "Full ingestion started",
        "job_id": job_id,
    }


@app.get("/api/v1/ingestion/status/{job_id}", tags=["Ingestion"])
def get_full_ingestion_status(job_id: str):
    job = JOBS.get(job_id)

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Ingestion job not found.",
        )

    return job


# -----------------------------
# Article endpoints
# -----------------------------

@app.get("/api/v1/articles", tags=["Articles"])
def get_articles(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    articles = list_articles(
        db=db,
        limit=limit,
        offset=offset,
    )

    return {
        "count": len(articles),
        "articles": [
            {
                "id": article.id,
                "url": article.url,
                "title": article.title,
                "content_hash": article.content_hash,
            }
            for article in articles
        ],
    }


@app.get("/api/v1/articles/{article_id}", tags=["Articles"])
def get_article_by_id(
    article_id: int,
    db: Session = Depends(get_db),
):
    article = get_article(db, article_id)

    if article is None:
        raise HTTPException(
            status_code=404,
            detail="Article not found.",
        )

    return {
        "id": article.id,
        "url": article.url,
        "title": article.title,
        "text": article.text,
        "content_hash": article.content_hash,
        "status": article.status,
    }


# -----------------------------
# Search and indexing endpoints
# -----------------------------

@app.post("/api/v1/index/rebuild", tags=["Search"])
def rebuild_search_index(db: Session = Depends(get_db)):
    return index_all_articles(db)


@app.post("/api/v1/index/{article_id}", tags=["Search"])
def index_single_article(
    article_id: int,
    db: Session = Depends(get_db),
):
    try:
        return index_article(db, article_id)

    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc


@app.get("/api/v1/search", tags=["Search"])
def semantic_search(
    q: str = Query(..., min_length=1, max_length=1000),
    top_k: int = Query(default=5, ge=1, le=20),
    db: Session = Depends(get_db),
):
    try:
        results = search_knowledge(
            db=db,
            query=q,
            top_k=top_k,
        )

        return {
            "query": q,
            "results_count": len(results),
            "results": results,
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc


# -----------------------------
# Human escalation helper
# -----------------------------

def create_escalation_record(
    db: Session,
    question: str,
):
    escalation = Escalation(
        question=question,
        status="pending",
    )

    db.add(escalation)
    db.commit()
    db.refresh(escalation)

    return escalation


def escalation_to_dict(escalation: Escalation):
    return {
        "id": escalation.id,
        "question": escalation.question,
        "status": escalation.status,
        "expert_answer": escalation.expert_answer,
        "expert_name": escalation.expert_name,
        "created_at": escalation.created_at.isoformat(),
        "resolved_at": (
            escalation.resolved_at.isoformat()
            if escalation.resolved_at
            else None
        ),
    }


# -----------------------------
# Ask endpoint with automatic escalation
# -----------------------------

@app.get("/api/v1/ask", tags=["Knowledge Assistant"])
def ask_question(
    q: str = Query(..., min_length=1, max_length=1000),
    top_k: int = Query(default=5, ge=1, le=10),
    db: Session = Depends(get_db),
):
    try:
        result = answer_question(
            db=db,
            question=q,
            top_k=top_k,
        )

        if result.get("status") == "insufficient_evidence":
            escalation = create_escalation_record(db, q)

            result["escalation"] = {
                "id": escalation.id,
                "status": escalation.status,
                "message": "This question has been sent for expert review.",
            }

        return result

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except RuntimeError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc


# -----------------------------
# Human escalation endpoints
# -----------------------------

@app.post("/api/v1/escalations", tags=["Human Escalation"])
def create_escalation(
    request: EscalationCreate,
    db: Session = Depends(get_db),
):
    escalation = create_escalation_record(
        db,
        request.question,
    )

    return {
        "message": "Escalation created successfully.",
        "escalation": escalation_to_dict(escalation),
    }


@app.get("/api/v1/escalations", tags=["Human Escalation"])
def list_escalations(
    status: str = Query(default="pending"),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    if status not in ("pending", "resolved", "all"):
        raise HTTPException(
            status_code=400,
            detail="Status must be pending, resolved, or all.",
        )

    statement = select(Escalation).order_by(
        Escalation.created_at.desc()
    )

    if status != "all":
        statement = statement.where(
            Escalation.status == status
        )

    statement = statement.limit(limit)

    escalations = db.execute(statement).scalars().all()

    return {
        "count": len(escalations),
        "escalations": [
            escalation_to_dict(item)
            for item in escalations
        ],
    }


@app.post(
    "/api/v1/escalations/{escalation_id}/resolve",
    tags=["Human Escalation"],
)
def resolve_escalation(
    escalation_id: int,
    request: EscalationResolve,
    db: Session = Depends(get_db),
):
    escalation = db.get(Escalation, escalation_id)

    if escalation is None:
        raise HTTPException(
            status_code=404,
            detail="Escalation not found.",
        )

    if escalation.status == "resolved":
        raise HTTPException(
            status_code=409,
            detail="This escalation has already been resolved.",
        )

    escalation.expert_answer = request.expert_answer
    escalation.expert_name = request.expert_name
    escalation.status = "resolved"
    escalation.resolved_at = datetime.now(timezone.utc)

    try:
        indexing_result = index_expert_answer(db, escalation)
        db.commit()
        db.refresh(escalation)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Expert answer saved failed during indexing.",
        )

    return {
        "message": "Expert answer resolved and indexed successfully.",
        "escalation": escalation_to_dict(escalation),
        "indexing": indexing_result,
    }


@app.get("/api/v1/ingestion/scheduler", tags=["Ingestion"])
def scheduler_status():
    from app.services.scheduler import scheduler

    return {
        "scheduler_running": scheduler.running,
        "scheduled_jobs": [
            {
                "id": job.id,
                "next_run_time": str(job.next_run_time),
            }
            for job in scheduler.get_jobs()
        ],
    }    