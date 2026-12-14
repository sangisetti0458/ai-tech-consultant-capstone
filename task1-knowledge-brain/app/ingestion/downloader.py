import asyncio
import logging
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone

import httpx

from app.ingestion.article_parser import extract_article
from app.ingestion.sitemap import validate_article_url


logger = logging.getLogger(__name__)

REQUEST_TIMEOUT = 20.0
MAX_RETRIES = 3
MAX_CONCURRENT_REQUESTS = 5

USER_AGENT = (
    "AI-Tech-Consultant/0.1 "
    "(educational project; contact: project-maintainer)"
)


class ArticleDownloader:
    def __init__(self):
        self.semaphore = asyncio.Semaphore(
            MAX_CONCURRENT_REQUESTS
        )
        self.timeout = httpx.Timeout(REQUEST_TIMEOUT)

    async def download_article(
        self,
        client: httpx.AsyncClient,
        url: str,
    ) -> dict:

        if not validate_article_url(url):
            raise ValueError("URL is outside the approved host.")

        async with self.semaphore:
            for attempt in range(MAX_RETRIES):
                try:
                    response = await client.get(url)
                    response.raise_for_status()

                    content_type = response.headers.get(
                        "content-type", ""
                    ).lower()

                    if "text/html" not in content_type:
                        raise ValueError(
                            "The response is not an HTML document."
                        )

                    result = extract_article(
                        url=url,
                        html=response.text,
                    )

                    if not result["text"].strip():
                        raise ValueError(
                            "No readable article text was extracted."
                        )

                    logger.info(
                        "Extracted article: %s",
                        result["title"] or url,
                    )

                    return result

                except httpx.HTTPStatusError as exc:
                    status = exc.response.status_code

                    if 400 <= status < 500 and status != 429:
                        raise

                    if attempt == MAX_RETRIES - 1:
                        raise

                    retry_after = exc.response.headers.get(
                        "Retry-After"
                    )

                    delay = 2 ** attempt

                    if retry_after:
                        try:
                            delay = max(0, min(float(retry_after), 60))
                        except ValueError:
                            try:
                                retry_date = parsedate_to_datetime(
                                    retry_after
                                )
                                delay = max(
                                    0,
                                    min(
                                        (
                                            retry_date - datetime.now(
                                                timezone.utc
                                            )
                                        ).total_seconds(),
                                        60,
                                    ),
                                )
                            except (TypeError, ValueError):
                                pass

                    await asyncio.sleep(delay)

                except httpx.TransportError:
                    if attempt == MAX_RETRIES - 1:
                        raise

                    await asyncio.sleep(2 ** attempt)

            raise RuntimeError("Article download failed.")

    async def download_many(
        self,
        urls: list[str],
    ) -> list[dict]:

        headers = {"User-Agent": USER_AGENT}

        async with httpx.AsyncClient(
            timeout=self.timeout,
            follow_redirects=False,
            headers=headers,
        ) as client:

            tasks = [
                self.download_article(client, url)
                for url in urls
            ]

            results = await asyncio.gather(
                *tasks,
                return_exceptions=True,
            )

        successful = []

        for url, result in zip(urls, results):
            if isinstance(result, Exception):
                logger.warning(
                    "Skipping article %s: %s",
                    url,
                    result,
                )
            else:
                successful.append(result)

        return successful