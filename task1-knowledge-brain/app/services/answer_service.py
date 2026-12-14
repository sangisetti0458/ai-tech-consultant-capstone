from sqlalchemy.orm import Session

from app.services.search_service import search_knowledge
from app.services.gemini_service import generate_answer


MIN_RELEVANCE_SCORE = 0.58


def insufficient_response(question: str) -> dict:
    return {
        "status": "insufficient_evidence",
        "question": question,
        "answer": (
            "I could not find sufficiently relevant documentation "
            "to answer this question reliably."
        ),
        "sources": [],
        "model": "gemini",
    }


def answer_question(
    db: Session,
    question: str,
    top_k: int = 5,
) -> dict:

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    question = question.strip()

    if top_k < 1 or top_k > 10:
        raise ValueError("top_k must be between 1 and 10.")

    try:
        retrieved_sources = search_knowledge(
            db=db,
            query=question,
            top_k=top_k,
        )
    except Exception as exc:
        raise RuntimeError(
            f"Knowledge retrieval failed: {str(exc)}"
        ) from exc

    sources = [
        source for source in retrieved_sources
        if source.get("score", 0) >= MIN_RELEVANCE_SCORE
    ]

    if not sources:
        return insufficient_response(question)

    # Build context for the AI model.
    context_parts = []

    for index, source in enumerate(sources, start=1):
        source_type = source.get("source_type", "article")

        if source_type == "expert_answer":
            source_details = (
                f"Source type: Approved expert answer\n"
                f"Expert: {source.get('expert_name', 'Unknown')}\n"
                f"Original question: {source['title']}\n"
            )

        elif source_type == "article_image":
            source_details = (
                f"Source type: Article image\n"
                f"Title: {source['title']}\n"
                f"Article URL: {source.get('url') or 'Not available'}\n"
                f"Image URL: {source.get('image_url') or 'Not available'}\n"
            )

        else:
            source_details = (
                f"Source type: Website documentation\n"
                f"Title: {source['title']}\n"
                f"URL: {source.get('url') or 'Not available'}\n"
            )

        context_parts.append(
            f"[{index}]\n"
            f"{source_details}"
            f"Content:\n{source['text']}"
        )

    context = "\n\n".join(context_parts)

    # Generate grounded answer.
    try:
        answer = generate_answer(
            question=question,
            context=context,
        )
    except Exception as exc:
        raise RuntimeError(
            "The AI answer provider is temporarily unavailable."
        ) from exc

    if not answer or not answer.strip():
        raise RuntimeError("Gemini returned an empty response.")

    answer = answer.strip()

    # Detect insufficient evidence responses.
    insufficient_markers = [
        "INSUFFICIENT_EVIDENCE",
        "does not contain any information",
        "does not contain information",
        "documentation does not contain",
        "documentation doesn't contain",
        "not covered in the provided documentation",
        "not mentioned in the provided documentation",
        "cannot find relevant information",
        "does not provide information",
        "not enough information",
        "no relevant information",
    ]

    if any(
        marker.lower() in answer.lower()
        for marker in insufficient_markers
    ):
        return insufficient_response(question)

    # Format source citations.
    formatted_sources = []

    for index, source in enumerate(sources, start=1):
        source_type = source.get("source_type", "article")

        citation = {
            "source_id": index,
            "source_type": source_type,
            "title": source.get("title"),
            "score": round(
                float(source.get("score", 0)), 4
            ),
        }

        if source_type == "expert_answer":
            citation.update({
                "expert_knowledge_id": source.get(
                    "expert_knowledge_id"
                ),
                "escalation_id": source.get("escalation_id"),
                "expert_name": source.get("expert_name"),
                "url": None,
            })

        elif source_type == "article_image":
            citation.update({
                "article_id": source.get("article_id"),
                "image_id": source.get("image_id"),
                "url": source.get("url"),
                "image_url": source.get("image_url"),
            })

        else:
            citation.update({
                "article_id": source.get("article_id"),
                "url": source.get("url"),
            })

        formatted_sources.append(citation)

    return {
        "status": "answered",
        "question": question,
        "answer": answer,
        "sources": formatted_sources,
        "model": "gemini",
    }