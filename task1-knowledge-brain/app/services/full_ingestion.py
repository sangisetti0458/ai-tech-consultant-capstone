from uuid import uuid4

from app.database import SessionLocal
from app.ingestion.sitemap import fetch_sitemap
from app.services.batch_ingestion import ingest_batch


JOBS = {}


def create_ingestion_job():
    job_id = str(uuid4())

    JOBS[job_id] = {
        "status": "queued",
        "total": 0,
        "processed": 0,
        "successful": 0,
        "failed": 0,
        "new_articles": 0,
        "updated_articles": 0,
        "unchanged_articles": 0,
        "next_offset": 0,
        "errors": [],
    }

    return job_id


async def run_full_ingestion(job_id: str):

    if job_id not in JOBS:
        raise ValueError("Unknown ingestion job.")

    job = JOBS[job_id]

    if job["status"] == "running":
        raise RuntimeError("This ingestion job is already running.")

    db = SessionLocal()

    try:
        job["status"] = "running"

        urls = await fetch_sitemap()

        if not urls:
            raise RuntimeError("Sitemap returned no URLs.")

        # Avoid restarting an already partially processed job.
        if job["total"] == 0:
            job["total"] = len(urls)

        if job["total"] != len(urls):
            raise RuntimeError(
                "Sitemap size changed. Create a new ingestion job."
            )

        batch_size = 10

        for offset in range(
            job["next_offset"],
            len(urls),
            batch_size,
        ):
            batch = urls[offset:offset + batch_size]

            try:
                result = await ingest_batch(db, batch)

                for key in (
                    "successful",
                    "failed",
                    "new_articles",
                    "updated_articles",
                    "unchanged_articles",
                ):
                    job[key] += result.get(key, 0)

                job["errors"].extend(
                    result.get("errors", [])
                )

            except Exception as exc:
                db.rollback()

                job["failed"] += len(batch)
                job["errors"].append({
                    "offset": offset,
                    "error": str(exc),
                })

            job["processed"] += len(batch)
            job["next_offset"] = offset + len(batch)

        job["status"] = (
            "completed_with_errors"
            if job["failed"] > 0
            else "completed"
        )

    except Exception as exc:
        job["status"] = "failed"
        job["errors"].append(str(exc))

    finally:
        db.close()