import json

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import (
    Article,
    ArticleImage,
    DocumentChunk,
    ExpertKnowledge,
)
from app.services.chunking import chunk_text
from app.services.embedding_service import embed_text, embed_texts


def index_article_images(db: Session, article_id: int) -> dict:
    """Generate embeddings for article image descriptions."""

    images = db.scalars(
        select(ArticleImage).where(
            ArticleImage.article_id == article_id,
            ArticleImage.analysis.is_not(None),
        )
    ).all()

    if not images:
        return {
            "article_id": article_id,
            "images_indexed": 0,
        }

    texts = [
        (
            f"Image description: {image.analysis}\n"
            f"Alt text: {image.alt_text or ''}\n"
            f"Article context: {image.context or ''}"
        )
        for image in images
    ]

    embeddings = embed_texts(texts)

    try:
        for image, embedding in zip(images, embeddings):
            image.embedding_json = json.dumps(embedding)

        db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        "article_id": article_id,
        "images_indexed": len(images),
    }


def index_article(db: Session, article_id: int) -> dict:
    """Create or replace searchable article and image indexes."""

    article = db.get(Article, article_id)

    if article is None:
        raise ValueError(f"Article {article_id} was not found.")

    chunks = chunk_text(article.text)
    embeddings = embed_texts(chunks)

    try:
        db.execute(
            delete(DocumentChunk).where(
                DocumentChunk.article_id == article_id
            )
        )

        for index, (text, embedding) in enumerate(
            zip(chunks, embeddings)
        ):
            db.add(
                DocumentChunk(
                    article_id=article_id,
                    chunk_index=index,
                    text=text,
                    embedding_json=json.dumps(embedding),
                )
            )

        db.commit()

        image_result = index_article_images(db, article_id)

    except Exception:
        db.rollback()
        raise

    return {
        "article_id": article_id,
        "title": article.title,
        "chunks_created": len(chunks),
        "images_indexed": image_result["images_indexed"],
    }


def index_all_articles(db: Session) -> dict:
    """Index every active article and its image descriptions."""

    article_ids = db.scalars(
        select(Article.id).where(
            Article.status == "active"
        )
    ).all()

    results = []
    failures = []

    for article_id in article_ids:
        try:
            results.append(index_article(db, article_id))

        except Exception as exc:
            failures.append({
                "article_id": article_id,
                "error": str(exc),
            })

    return {
        "articles_found": len(article_ids),
        "articles_indexed": len(results),
        "images_indexed": sum(
            item["images_indexed"] for item in results
        ),
        "failed": len(failures),
        "failures": failures,
        "results": results,
    }


def index_expert_answer(db: Session, escalation) -> dict:
    """Index an approved expert answer."""

    if not escalation.expert_answer:
        raise ValueError("Expert answer is empty.")

    searchable_text = (
        f"Question: {escalation.question}\n"
        f"Expert answer: {escalation.expert_answer}"
    )

    embedding = embed_text(searchable_text)

    record = db.query(ExpertKnowledge).filter(
        ExpertKnowledge.escalation_id == escalation.id
    ).first()

    if record is None:
        record = ExpertKnowledge(
            escalation_id=escalation.id,
            question=escalation.question,
            answer=escalation.expert_answer,
            expert_name=escalation.expert_name,
            embedding_json=json.dumps(embedding),
            status="active",
        )
        db.add(record)

    else:
        record.question = escalation.question
        record.answer = escalation.expert_answer
        record.expert_name = escalation.expert_name
        record.embedding_json = json.dumps(embedding)
        record.status = "active"

    db.flush()

    return {
        "expert_knowledge_id": record.id,
        "status": "indexed",
    }