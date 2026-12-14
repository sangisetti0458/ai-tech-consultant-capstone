import hashlib
import json

from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup


ALLOWED_HOST = "support.brilliantdirectories.com"


def extract_article(url: str, html: str) -> dict:
    parsed_url = urlparse(url)

    if (
        parsed_url.scheme not in {"http", "https"}
        or parsed_url.hostname != ALLOWED_HOST
        or parsed_url.username is not None
        or parsed_url.password is not None
    ):
        raise ValueError("URL is outside the approved help-center host.")

    soup = BeautifulSoup(html, "lxml")

    for element in soup.select(
        "script, style, nav, footer, header, noscript"
    ):
        element.decompose()

    title_tag = soup.find("h1") or soup.find("title")
    title = title_tag.get_text(" ", strip=True) if title_tag else ""

    content = soup.select_one(
        "article, .article-body, .article-content, "
        ".solution-content, .content-body, main"
    )

    if content is None:
        content = soup.body or soup

    sections = []
    heading_stack = []

    for element in content.find_all(
        ["h1", "h2", "h3", "h4", "p", "li"],
        recursive=True,
    ):
        text = element.get_text(" ", strip=True)

        if not text:
            continue

        if element.name.startswith("h"):
            level = int(element.name[1])
            heading_stack = [
                item for item in heading_stack
                if item[0] < level
            ]
            heading_stack.append((level, text))

            sections.append({
                "type": element.name,
                "text": text,
                "heading_context": " > ".join(
                    item[1] for item in heading_stack
                ),
            })
        else:
            context = " > ".join(
                item[1] for item in heading_stack
            )

            sections.append({
                "type": element.name,
                "text": text,
                "heading_context": context,
            })

    # Preserve headings with the content for retrieval.
    text_parts = []

    for section in sections:
        if section["type"].startswith("h"):
            text_parts.append(
                f"\n{'#' * int(section['type'][1])} "
                f"{section['text']}"
            )
        else:
            context = section.get("heading_context", "")
            prefix = f"[{context}] " if context else ""
            text_parts.append(prefix + section["text"])

    article_text = "\n".join(text_parts)

    images = []
    seen_urls = set()

    for image in content.find_all("img"):
        candidates = [
            image.get("src"),
            image.get("data-src"),
            image.get("data-original"),
            image.get("data-lazy-src"),
        ]

        srcset = image.get("srcset") or image.get("data-srcset")

        if srcset:
            for item in srcset.split(","):
                candidate = item.strip().split(" ")[0]
                if candidate:
                    candidates.append(candidate)

        for candidate in candidates:
            if not candidate:
                continue

            image_url = urljoin(url, candidate)
            parsed_image_url = urlparse(image_url)

            if parsed_image_url.scheme not in {"http", "https"}:
                continue

            if image_url in seen_urls:
                continue

            seen_urls.add(image_url)

            parent = image.parent
            caption = ""

            if parent:
                figure = parent.find_parent("figure")

                if figure:
                    caption_tag = figure.find("figcaption")

                    if caption_tag:
                        caption = caption_tag.get_text(
                            " ", strip=True
                        )

            images.append({
                "url": image_url,
                "alt": image.get("alt", ""),
                "caption": caption,
                "context": (
                    parent.get_text(" ", strip=True)
                    if parent else ""
                ),
            })

    hash_content = {
        "text": article_text,
        "images": images,
    }

    content_hash = hashlib.sha256(
        json.dumps(
            hash_content,
            sort_keys=True,
            ensure_ascii=False,
        ).encode("utf-8")
    ).hexdigest()

    return {
        "url": url,
        "title": title,
        "text": article_text,
        "sections": sections,
        "images": images,
        "content_hash": content_hash,
        "extracted_at": datetime.now(timezone.utc).isoformat(),
    }