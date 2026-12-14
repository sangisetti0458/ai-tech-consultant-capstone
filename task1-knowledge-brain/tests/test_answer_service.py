from unittest.mock import MagicMock, patch

from app.services.answer_service import answer_question


def test_expert_answer_citation():
    expert_source = {
        "source_type": "expert_answer",
        "title": "How can I update my business contact information?",
        "text": "Contact support to update business information.",
        "score": 0.949,
        "expert_knowledge_id": 1,
        "escalation_id": 1,
        "expert_name": "Support Expert",
    }

    with patch(
        "app.services.answer_service.search_knowledge",
        return_value=[expert_source],
    ), patch(
        "app.services.answer_service.generate_answer",
        return_value="Contact support to update your business information.",
    ):
        result = answer_question(
            db=MagicMock(),
            question="How can I update my business contact information?",
        )

    assert result["status"] == "answered"
    assert result["sources"][0]["source_type"] == "expert_answer"
    assert result["sources"][0]["expert_knowledge_id"] == 1
    assert result["sources"][0]["escalation_id"] == 1
    assert result["sources"][0]["expert_name"] == "Support Expert"


def test_article_citation():
    article_source = {
        "source_type": "article",
        "title": "Payment Settings",
        "text": "You can configure payment settings from your dashboard.",
        "score": 0.822,
        "article_id": 10,
        "url": "https://support.brilliantdirectories.com/payment-settings",
    }

    with patch(
        "app.services.answer_service.search_knowledge",
        return_value=[article_source],
    ), patch(
        "app.services.answer_service.generate_answer",
        return_value="Configure payment settings from your dashboard.",
    ):
        result = answer_question(
            db=MagicMock(),
            question="Where can I configure payment settings?",
        )

    assert result["status"] == "answered"
    assert result["sources"][0]["source_type"] == "article"
    assert result["sources"][0]["article_id"] == 10
    assert result["sources"][0]["url"] == article_source["url"]


def test_article_image_citation():
    image_source = {
        "source_type": "article_image",
        "title": "Profile Photos and Logos",
        "text": "The image shows profile photo and cover image settings.",
        "score": 0.91,
        "article_id": 20,
        "image_id": 35,
        "url": "https://support.brilliantdirectories.com/profile-settings",
        "image_url": "https://example.com/profile-settings.png",
    }

    with patch(
        "app.services.answer_service.search_knowledge",
        return_value=[image_source],
    ), patch(
        "app.services.answer_service.generate_answer",
        return_value="You can manage profile photos in profile settings.",
    ):
        result = answer_question(
            db=MagicMock(),
            question="Where are profile photo settings?",
        )

    citation = result["sources"][0]

    assert result["status"] == "answered"
    assert citation["source_type"] == "article_image"
    assert citation["article_id"] == 20
    assert citation["image_id"] == 35
    assert citation["url"] == image_source["url"]
    assert citation["image_url"] == image_source["image_url"]


def test_insufficient_evidence():
    with patch(
        "app.services.answer_service.search_knowledge",
        return_value=[],
    ):
        result = answer_question(
            db=MagicMock(),
            question="What is the weather on Mars?",
        )

    assert result["status"] == "insufficient_evidence"
    assert result["sources"] == []


def test_low_relevance_returns_insufficient_evidence():
    source = {
        "source_type": "article",
        "title": "Unrelated article",
        "text": "Unrelated information.",
        "score": 0.30,
        "article_id": 1,
        "url": "https://example.com/article",
    }

    with patch(
        "app.services.answer_service.search_knowledge",
        return_value=[source],
    ):
        result = answer_question(
            db=MagicMock(),
            question="How do I configure my account?",
        )

    assert result["status"] == "insufficient_evidence"
    assert result["sources"] == []


def test_article_image_citation():
    image_source = {
        "source_type": "article_image",
        "title": "Profile Photos, Logos & Cover",
        "text": "Instructions for uploading profile photos and cover images.",
        "score": 0.87,
        "article_id": 10,
        "image_id": 25,
        "url": "https://support.brilliantdirectories.com/article",
        "image_url": "https://example.com/profile.png",
    }

    with patch(
        "app.services.answer_service.search_knowledge",
        return_value=[image_source],
    ), patch(
        "app.services.answer_service.generate_answer",
        return_value="Upload the image through the profile settings.",
    ):
        result = answer_question(
            db=MagicMock(),
            question="How do I upload a profile photo?",
        )

    assert result["status"] == "answered"
    assert result["sources"][0]["source_type"] == "article_image"
    assert result["sources"][0]["image_id"] == 25
    assert result["sources"][0]["image_url"] == image_source["image_url"]    