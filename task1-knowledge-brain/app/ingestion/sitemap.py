import asyncio
import logging
import xml.etree.ElementTree as ET

from urllib.parse import urlparse

import httpx


logger = logging.getLogger(__name__)

SITEMAP_URL = (
    "https://support.brilliantdirectories.com/support/sitemap.xml"
)

ALLOWED_HOST = "support.brilliantdirectories.com"

REQUEST_TIMEOUT = 20.0
MAX_RETRIES = 3
MAX_SITEMAPS = 100


def validate_article_url(url: str) -> bool:
    try:
        parsed = urlparse(url)

        return (
            parsed.scheme in {"http", "https"}
            and parsed.hostname == ALLOWED_HOST
            and parsed.username is None
            and parsed.password is None
        )
    except (ValueError, TypeError):
        return False


def parse_sitemap_xml(xml_content: str) -> tuple[str, list]:
    try:
        root = ET.fromstring(xml_content)
    except ET.ParseError as exc:
        raise ValueError("Invalid sitemap XML.") from exc

    root_type = root.tag.split("}")[-1]

    if root_type not in {"urlset", "sitemapindex"}:
        raise ValueError("Unsupported sitemap XML format.")

    entries = []

    for element in root:
        item_type = element.tag.split("}")[-1]

        if item_type not in {"url", "sitemap"}:
            continue

        item = {}

        for child in element:
            tag = child.tag.split("}")[-1]

            if tag in {"loc", "lastmod"} and child.text:
                item[tag] = child.text.strip()

        if item.get("loc"):
            entries.append(item)

    return root_type, entries


def parse_sitemap(xml_content: str) -> list[str]:
    root_type, entries = parse_sitemap_xml(xml_content)

    if root_type != "urlset":
        return []

    return sorted({
        item["loc"]
        for item in entries
        if validate_article_url(item["loc"])
    })


def parse_sitemap_manifest(xml_content: str) -> list[dict]:
    root_type, entries = parse_sitemap_xml(xml_content)

    if root_type != "urlset":
        return []

    manifest = []
    seen = set()

    for item in entries:
        url = item["loc"]

        if validate_article_url(url) and url not in seen:
            manifest.append({
                "url": url,
                "lastmod": item.get("lastmod"),
            })
            seen.add(url)

    return manifest


async def fetch_xml(
    client: httpx.AsyncClient,
    url: str,
) -> str:

    if not validate_article_url(url):
        raise ValueError(
            "Sitemap URL is outside the approved host."
        )

    for attempt in range(MAX_RETRIES):
        try:
            response = await client.get(url)
            response.raise_for_status()

            return response.text

        except httpx.HTTPStatusError as exc:
            status_code = exc.response.status_code

            if (
                400 <= status_code < 500
                and status_code != 429
            ):
                raise

            if attempt == MAX_RETRIES - 1:
                raise

            await asyncio.sleep(2 ** attempt)

        except httpx.TransportError:
            if attempt == MAX_RETRIES - 1:
                raise

            await asyncio.sleep(2 ** attempt)

    raise RuntimeError("Unable to fetch sitemap.")


async def fetch_sitemap_manifest(
    sitemap_url: str = SITEMAP_URL,
) -> list[dict]:

    if not validate_article_url(sitemap_url):
        raise ValueError("Invalid sitemap URL.")

    manifest = []
    visited = set()
    pending = [sitemap_url]

    timeout = httpx.Timeout(REQUEST_TIMEOUT)

    async with httpx.AsyncClient(
        timeout=timeout,
        follow_redirects=False,
        headers={
            "User-Agent": "AI-Tech-Consultant/0.1"
        },
    ) as client:

        while pending:

            current_url = pending.pop(0)

            if current_url in visited:
                continue

            if len(visited) >= MAX_SITEMAPS:
                raise RuntimeError(
                    "Maximum sitemap limit exceeded."
                )

            visited.add(current_url)

            xml_content = await fetch_xml(
                client,
                current_url,
            )

            root_type, entries = parse_sitemap_xml(
                xml_content
            )

            if root_type == "sitemapindex":

                for item in entries:
                    child_url = item["loc"]

                    if not validate_article_url(child_url):
                        logger.warning(
                            "Skipping external sitemap: %s",
                            child_url,
                        )
                        continue

                    if child_url not in visited:
                        pending.append(child_url)

            elif root_type == "urlset":

                for item in entries:
                    article_url = item["loc"]

                    if validate_article_url(article_url):
                        manifest.append({
                            "url": article_url,
                            "lastmod": item.get("lastmod"),
                        })

    # Remove duplicate article URLs.
    unique_manifest = {}

    for item in manifest:
        unique_manifest[item["url"]] = item

    result = sorted(
        unique_manifest.values(),
        key=lambda item: item["url"],
    )

    if not result:
        raise RuntimeError(
            "Sitemap returned no valid article URLs."
        )

    logger.info(
        "Recursive sitemap discovered %s articles.",
        len(result),
    )

    return result


async def fetch_sitemap(
    sitemap_url: str = SITEMAP_URL,
) -> list[str]:

    manifest = await fetch_sitemap_manifest(
        sitemap_url=sitemap_url
    )

    return [
        item["url"]
        for item in manifest
    ]