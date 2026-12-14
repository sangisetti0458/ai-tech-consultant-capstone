from datetime import datetime, timezone

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Article(Base):
    __tablename__ = "articles"

    __table_args__ = (
        UniqueConstraint("url", name="uq_articles_url"),
    )

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )
    url: Mapped[str] = mapped_column(
        String(2048), nullable=False
    )
    title: Mapped[str] = mapped_column(
        String(500), default="", nullable=False
    )
    text: Mapped[str] = mapped_column(
        Text, default="", nullable=False
    )
    content_hash: Mapped[str] = mapped_column(
        String(64), nullable=False
    )
    status: Mapped[str] = mapped_column(
        String(30), default="active", nullable=False
    )
    extracted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )
    article_id: Mapped[int] = mapped_column(
        ForeignKey("articles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    chunk_index: Mapped[int] = mapped_column(
        Integer, nullable=False
    )
    text: Mapped[str] = mapped_column(
        Text, nullable=False
    )
    embedding_json: Mapped[str] = mapped_column(
        Text, nullable=False
    )


class SitemapEntry(Base):
    __tablename__ = "sitemap_entries"

    __table_args__ = (
        UniqueConstraint("url", name="uq_sitemap_entries_url"),
    )

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )
    url: Mapped[str] = mapped_column(
        String(2048), nullable=False
    )
    lastmod: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )
    status: Mapped[str] = mapped_column(
        String(30), default="active", nullable=False
    )
    first_seen_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    last_seen_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class Escalation(Base):
    __tablename__ = "escalations"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    question: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30), default="pending", nullable=False
    )

    expert_answer: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    expert_name: Mapped[str | None] = mapped_column(
        String(200), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    resolved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

class ExpertKnowledge(Base):
    __tablename__ = "expert_knowledge"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    escalation_id: Mapped[int] = mapped_column(
        ForeignKey("escalations.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )

    question: Mapped[str] = mapped_column(Text, nullable=False)
    answer: Mapped[str] = mapped_column(Text, nullable=False)
    expert_name: Mapped[str] = mapped_column(
        String(200), nullable=False
    )

    embedding_json: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30), default="active", nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )    


class ArticleImage(Base):
    __tablename__ = "article_images"

    __table_args__ = (
        UniqueConstraint(
            "article_id",
            "image_url",
            name="uq_article_images_article_url",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    article_id: Mapped[int] = mapped_column(
        ForeignKey("articles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    image_url: Mapped[str] = mapped_column(
        String(2048), nullable=False
    )

    alt_text: Mapped[str] = mapped_column(
        Text, default="", nullable=False
    )

    context: Mapped[str] = mapped_column(
        Text, default="", nullable=False
    )

    analysis: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    embedding_json: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )