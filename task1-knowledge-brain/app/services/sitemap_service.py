from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    SitemapEntry,
    Article,
    DocumentChunk,
)


def sync_sitemap_manifest(
    db: Session,
    manifest: list[dict],
) -> dict:

    if not manifest:
        raise ValueError(
            "Empty sitemap manifest. Existing articles were not modified."
        )

    existing_entries = {
        entry.url: entry
        for entry in db.scalars(
            select(SitemapEntry)
        ).all()
    }

    seen_urls = set()

    results = {
        "discovered": len(manifest),
        "new": 0,
        "changed": 0,
        "unchanged": 0,
        "removed": 0,
    }

    now = datetime.now(timezone.utc)

    try:
        for item in manifest:

            url = item.get("url")
            lastmod = item.get("lastmod")

            if not url:
                continue

            if url in seen_urls:
                continue

            seen_urls.add(url)

            entry = existing_entries.get(url)

            if entry is None:

                entry = SitemapEntry(
                    url=url,
                    lastmod=lastmod,
                    status="active",
                    first_seen_at=now,
                    last_seen_at=now,
                )

                db.add(entry)

                results["new"] += 1

            else:

                if lastmod and entry.lastmod != lastmod:
                    results["changed"] += 1
                else:
                    results["unchanged"] += 1

                if lastmod:
                    entry.lastmod = lastmod

                entry.status = "active"
                entry.last_seen_at = now

            article = db.scalar(
                select(Article).where(
                    Article.url == url
                )
            )

            if article:
                article.status = "active"

        # Deactivate URLs that are no longer in the sitemap.
        for url, entry in existing_entries.items():

            if (
                url not in seen_urls
                and entry.status == "active"
            ):

                entry.status = "inactive"

                article = db.scalar(
                    select(Article).where(
                        Article.url == url
                    )
                )

                if article:

                    article.status = "inactive"

                    db.query(DocumentChunk).filter(
                        DocumentChunk.article_id == article.id
                    ).delete(
                        synchronize_session=False
                    )

                results["removed"] += 1

        db.commit()

    except Exception:
        db.rollback()
        raise

    return results