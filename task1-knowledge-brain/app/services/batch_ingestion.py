import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ingestion.downloader import ArticleDownloader
from app.models import ArticleImage
from app.services.article_service import save_article

logger = logging.getLogger(__name__)


def save_article_images(
    db: Session,
    article_id: int,
    images: list[dict],
) -> int:
    """Save or update extracted article images."""

    existing_images = {
        item.image_url: item
        for item in db.scalars(
            select(ArticleImage).where(
                ArticleImage.article_id == article_id
            )
        ).all()
    }

    current_urls = set()

    for image in images:
        image_url = image.get("url")

        if not image_url:
            continue

        current_urls.add(image_url)

        existing = existing_images.get(image_url)

        if existing:
            existing.alt_text = image.get("alt", "")
            existing.context = image.get("context", "")
        else:
            db.add(
                ArticleImage(
                    article_id=article_id,
                    image_url=image_url,
                    alt_text=image.get("alt", ""),
                    context=image.get("context", ""),
                )
            )

    # Remove image records no longer present in the article.
    for image_url, existing in existing_images.items():
        if image_url not in current_urls:
            db.delete(existing)

    db.commit()

    return len(current_urls)


async def ingest_batch(
    db: Session,
    urls: list[str],
) -> dict:

    downloader = ArticleDownloader()

    results = {
        "requested": len(urls),
        "successful": 0,
        "failed": 0,
        "new_articles": 0,
        "updated_articles": 0,
        "unchanged_articles": 0,
        "images_saved": 0,
        "errors": [],
        "articles": [],
    }

    downloaded_articles = await downloader.download_many(urls)

    results["failed"] = len(urls) - len(downloaded_articles)

    for article_data in downloaded_articles:
        try:
            saved = save_article(db, article_data)

            image_count = save_article_images(
                db,
                saved["id"],
                article_data.get("images", []),
            )

            results["images_saved"] += image_count
            results["successful"] += 1

            if saved["is_new"]:
                results["new_articles"] += 1
            elif saved["content_changed"]:
                results["updated_articles"] += 1
            else:
                results["unchanged_articles"] += 1

            if saved["is_new"] or saved["content_changed"]:
                from app.services.indexing_service import index_article
                index_article(db, saved["id"])

            saved["images_count"] = image_count
            results["articles"].append(saved)

        except Exception as exc:
            db.rollback()

            results["failed"] += 1
            results["errors"].append({
                "url": article_data["url"],
                "error": str(exc),
            })

            logger.exception(
                "Failed to save article: %s",
                article_data["url"],
            )

    return results