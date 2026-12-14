import os
from dotenv import load_dotenv
load_dotenv()
import logging
import ipaddress
from urllib.parse import urlparse

import httpx
from google import genai
from google.genai import types
from sqlalchemy import select

from app.models import ArticleImage

logger = logging.getLogger(__name__)

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
MAX_IMAGE_BYTES = 8 * 1024 * 1024


def validate_image_url(url):
    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("Invalid image URL")

    if parsed.username or parsed.password:
        raise ValueError("Credentials in image URL are not allowed")

    try:
        address = ipaddress.ip_address(parsed.hostname)
        if not address.is_global:
            raise ValueError("Non-public image host is not allowed")
    except ValueError as exc:
        if "not allowed" in str(exc):
            raise

    return url


def analyze_image(db, image):
    validate_image_url(image.image_url)

    headers = {"User-Agent": "AI-Tech-Consultant/0.1"}

    with httpx.Client(
        timeout=20,
        follow_redirects=False,
        headers=headers,
    ) as http:
        response = http.get(image.image_url)
        response.raise_for_status()

        content_type = response.headers.get("content-type", "").split(";")[0].lower()

        if not content_type.startswith("image/"):
            raise ValueError("URL did not return an image")

        if len(response.content) > MAX_IMAGE_BYTES:
            raise ValueError("Image exceeds 8 MB limit")

        prompt = f"""
Describe this image for a technical support knowledge base.

Existing image alt text: {image.alt_text or "Not provided"}
Article context: {image.context or "Not provided"}

Identify visible interface elements, buttons, menus, labels,
settings, diagrams, or steps where applicable.

Do not guess unreadable text or infer details that are not visible.
If this is a screenshot, explain what it demonstrates.
Return a concise factual description.
"""

        result = client.models.generate_content(
            model=MODEL,
            contents=[
                prompt,
                types.Part.from_bytes(
                    data=response.content,
                    mime_type=content_type,
                ),
            ],
            config=types.GenerateContentConfig(
                temperature=0.2,
                max_output_tokens=400,
            ),
        )

    description = (result.text or "").strip()

    if not description:
        raise RuntimeError("Gemini returned an empty image description")

    image.analysis = description
    db.commit()

    return description


def analyze_pending_images(db, limit=5):
    images = db.scalars(
        select(ArticleImage)
        .where(
            (ArticleImage.analysis.is_(None)) |
            (ArticleImage.analysis.like("Alt text:%")) |
            (ArticleImage.analysis.like("Metadata-only (not vision analyzed):%"))
        )
        .order_by(ArticleImage.id)
        .limit(limit)
    ).all()

    results = {"processed": 0, "failed": 0, "errors": []}

    for image in images:
        try:
            analyze_image(db, image)
            results["processed"] += 1
            logger.info("Analyzed image ID %s", image.id)

        except Exception as exc:
            db.rollback()
            results["failed"] += 1
            results["errors"].append({
                "image_id": image.id,
                "error": str(exc)[:300],
            })
            logger.exception("Image analysis failed: %s", image.id)

    return results

def fill_metadata_fallback(db, limit=1000):
    """Store metadata-based descriptions without calling an AI model."""
    images = db.scalars(
        select(ArticleImage)
        .where(ArticleImage.analysis.is_(None))
        .order_by(ArticleImage.id)
        .limit(limit)
    ).all()

    processed = 0
    skipped = 0

    try:
        for image in images:
            alt = (image.alt_text or "").strip()
            context = (image.context or "").strip()

            if not alt and not context:
                skipped += 1
                continue

            image.analysis = (
                "Metadata-only (not vision analyzed):\n"
                f"Alt text: {alt or 'Not provided'}\n"
                f"Article context: {context or 'Not provided'}"
            )
            processed += 1

        db.commit()
    except Exception:
        db.rollback()
        raise

    return {
        "processed": processed,
        "skipped": skipped,
        "message": "No Gemini API calls were made."
    }    
