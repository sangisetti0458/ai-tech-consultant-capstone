import json
import re
import numpy as np

from collections import Counter
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Article, DocumentChunk, ExpertKnowledge, ArticleImage
from app.services.embedding_service import embed_text


STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were",
    "how", "what", "when", "where", "why", "who",
    "can", "could", "would", "should", "do", "does",
    "did", "i", "you", "we", "they", "he", "she",
    "it", "my", "your", "our", "their", "this",
    "that", "to", "for", "of", "in", "on", "at",
    "with", "and", "or", "by", "from", "about",
    "me", "please", "want", "need"
}


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-zA-Z0-9]+", text.lower())

    return [
        word for word in words
        if word not in STOP_WORDS and len(word) > 1
    ]


def calculate_keyword_score(
    query_tokens: list[str],
    title: str,
    content: str,
) -> float:

    if not query_tokens:
        return 0.0

    title_tokens = tokenize(title)
    content_tokens = tokenize(content)

    title_counts = Counter(title_tokens)
    content_counts = Counter(content_tokens)

    matched_weight = 0.0
    total_weight = 0.0

    for word in set(query_tokens):
        weight = 2.0 if word in title_counts else 1.0
        total_weight += weight

        if title_counts[word] > 0:
            matched_weight += weight
        elif content_counts[word] > 0:
            matched_weight += 1.0

    if total_weight == 0:
        return 0.0

    score = matched_weight / total_weight

    normalized_query = " ".join(query_tokens)
    normalized_title = " ".join(title_tokens)

    if normalized_query and normalized_query in normalized_title:
        score = min(1.0, score + 0.2)

    return score


def search_knowledge(
    db: Session,
    query: str,
    top_k: int = 5,
) -> list[dict]:

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if top_k < 1 or top_k > 20:
        raise ValueError("top_k must be between 1 and 20.")

    query_tokens = tokenize(query)

    query_embedding = np.asarray(
        embed_text(query),
        dtype=np.float32,
    )

    if not np.all(np.isfinite(query_embedding)):
        raise ValueError("Query embedding contains invalid values.")

    scored_results = []

    # Search existing article chunks.
    article_rows = db.execute(
        select(DocumentChunk, Article)
        .join(
            Article,
            DocumentChunk.article_id == Article.id,
        )
        .where(Article.status == "active")
    ).all()

    for chunk, article in article_rows:
        try:
            embedding = np.asarray(
                json.loads(chunk.embedding_json),
                dtype=np.float32,
            )

            if embedding.shape != query_embedding.shape:
                continue

            if not np.all(np.isfinite(embedding)):
                continue

            semantic_score = float(
                np.dot(query_embedding, embedding)
            )

            semantic_score = max(
                0.0,
                min(1.0, (semantic_score + 1.0) / 2.0),
            )

            keyword_score = calculate_keyword_score(
                query_tokens,
                article.title or "",
                chunk.text or "",
            )

            final_score = (
                0.65 * semantic_score
                + 0.35 * keyword_score
            )

            scored_results.append({
                "source_type": "article",
                "article_id": article.id,
                "title": article.title,
                "url": article.url,
                "chunk_id": chunk.id,
                "chunk_index": chunk.chunk_index,
                "text": chunk.text,
                "score": round(final_score, 6),
                "semantic_score": round(semantic_score, 6),
                "keyword_score": round(keyword_score, 6),
            })

        except (ValueError, TypeError, json.JSONDecodeError):
            continue


        # Search indexed article images.
    image_rows = db.execute(
        select(ArticleImage, Article)
        .join(Article, ArticleImage.article_id == Article.id)
        .where(
            Article.status == "active",
            ArticleImage.embedding_json.is_not(None),
        )
    ).all()

    for image, article in image_rows:
        try:
            embedding = np.asarray(
                json.loads(image.embedding_json),
                dtype=np.float32,
            )

            if embedding.shape != query_embedding.shape:
                continue

            if not np.all(np.isfinite(embedding)):
                continue

            semantic_score = float(np.dot(query_embedding, embedding))
            semantic_score = max(
                0.0, min(1.0, (semantic_score + 1.0) / 2.0)
            )

            image_text = (
                f"{image.analysis or ''} "
                f"{image.alt_text or ''} "
                f"{image.context or ''}"
            )

            keyword_score = calculate_keyword_score(
                query_tokens,
                article.title or "",
                image_text,
            )

            final_score = (
                0.65 * semantic_score + 0.35 * keyword_score
            )

            scored_results.append({
                "source_type": "article_image",
                "article_id": article.id,
                "image_id": image.id,
                "title": article.title,
                "url": article.url,
                "text": image_text,
                "image_url": image.image_url,
                "score": round(final_score, 6),
                "semantic_score": round(semantic_score, 6),
                "keyword_score": round(keyword_score, 6),
            })

        except (ValueError, TypeError, json.JSONDecodeError):
            continue    

    # Search approved expert answers.
    expert_records = db.scalars(
        select(ExpertKnowledge).where(
            ExpertKnowledge.status == "active"
        )
    ).all()

    for expert in expert_records:
        try:
            embedding = np.asarray(
                json.loads(expert.embedding_json),
                dtype=np.float32,
            )

            if embedding.shape != query_embedding.shape:
                continue

            if not np.all(np.isfinite(embedding)):
                continue

            semantic_score = float(
                np.dot(query_embedding, embedding)
            )

            semantic_score = max(
                0.0,
                min(1.0, (semantic_score + 1.0) / 2.0),
            )

            searchable_text = (
                f"Question: {expert.question}\n"
                f"Expert answer: {expert.answer}"
            )

            keyword_score = calculate_keyword_score(
                query_tokens,
                expert.question,
                searchable_text,
            )

            final_score = (
                0.65 * semantic_score
                + 0.35 * keyword_score
            )

            scored_results.append({
                "source_type": "expert_answer",
                "expert_knowledge_id": expert.id,
                "escalation_id": expert.escalation_id,
                "title": expert.question,
                "url": None,
                "expert_name": expert.expert_name,
                "text": expert.answer,
                "score": round(final_score, 6),
                "semantic_score": round(semantic_score, 6),
                "keyword_score": round(keyword_score, 6),
            })

        except (ValueError, TypeError, json.JSONDecodeError):
            continue

    scored_results.sort(
        key=lambda item: item["score"],
        reverse=True,
    )

    # Remove duplicate results from the same source.
        # Remove duplicate records while preserving multiple chunks/images
    unique_results = []
    seen_sources = set()

    for result in scored_results:
        source_type = result["source_type"]

        if source_type == "article":
            source_key = ("article", result.get("chunk_id"))

        elif source_type == "article_image":
            source_key = ("article_image", result.get("image_id"))

        else:
            source_key = (
                "expert_answer",
                result.get("expert_knowledge_id"),
            )

        if source_key in seen_sources:
            continue

        seen_sources.add(source_key)
        unique_results.append(result)

        if len(unique_results) >= top_k:
            break

    return unique_results