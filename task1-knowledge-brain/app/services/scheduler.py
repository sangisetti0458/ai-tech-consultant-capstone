import logging
from zoneinfo import ZoneInfo

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from app.database import SessionLocal
from app.ingestion.sitemap import fetch_sitemap_manifest
from app.services.sitemap_service import sync_sitemap_manifest
from app.services.full_ingestion import (
    JOBS,
    create_ingestion_job,
    run_full_ingestion,
)

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler(
    timezone=ZoneInfo("Asia/Kolkata")
)


async def daily_ingestion():
    # Avoid overlapping with a manually started ingestion.
    if any(
        job["status"] in ("queued", "running")
        for job in JOBS.values()
    ):
        logger.warning("Ingestion already running. Skipping scheduled run.")
        return

    db = SessionLocal()

    try:
        logger.info("Starting scheduled sitemap synchronization.")

        manifest = await fetch_sitemap_manifest()

        if not manifest:
            raise RuntimeError(
                "Sitemap returned no valid URLs. Skipping ingestion."
            )

        sync_result = sync_sitemap_manifest(db, manifest)
        logger.info("Sitemap sync result: %s", sync_result)

    except Exception:
        logger.exception("Scheduled sitemap synchronization failed.")
        return

    finally:
        db.close()

    job_id = create_ingestion_job()

    logger.info("Starting scheduled ingestion job: %s", job_id)

    await run_full_ingestion(job_id)

    logger.info(
        "Scheduled ingestion finished: %s",
        JOBS.get(job_id),
    )


def start_scheduler():
    if scheduler.running:
        return

    scheduler.add_job(
        daily_ingestion,
        trigger=CronTrigger(hour=2, minute=0),
        id="daily_knowledge_ingestion",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )

    scheduler.start()
    logger.info("Daily ingestion scheduler started. Runs at 2:00 AM IST.")


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Daily ingestion scheduler stopped.")