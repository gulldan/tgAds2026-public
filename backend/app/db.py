"""Database models and session management for tgAds backend."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from .config import settings

if TYPE_CHECKING:
    from collections.abc import AsyncIterator


class Base(DeclarativeBase):
    """SQLAlchemy declarative base for all ORM models."""


class Banner(Base):
    """Banner model representing a generated banner in the database.

    Attributes:
        id: Unique identifier for the banner.
        image_key: S3 object key for the banner image.
        image_url: Public URL of the banner image.
        text: Text displayed on the banner.
        style: Visual style used for generation.
        language: Language code (e.g., 'ru', 'en', 'es').
        prompt: Original prompt used for generation.
        created_at: Timestamp when banner was created.
        parent_id: ID of the parent banner (from which this was edited).
        root_id: ID of the root/original banner in the version chain.
        version_number: Version number (1 for originals).
        edit_prompt: The edit prompt used to create this version (null for originals).
    """

    __tablename__ = "banners"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    image_key: Mapped[str] = mapped_column(String(512))
    image_url: Mapped[str] = mapped_column(String(2048))
    text: Mapped[str] = mapped_column(String(512))
    style: Mapped[str | None] = mapped_column(String(32), index=True, nullable=True)
    language: Mapped[str] = mapped_column(String(8), index=True)
    prompt: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    # Versioning fields
    parent_id: Mapped[str | None] = mapped_column(
        String(32), ForeignKey("banners.id", ondelete="SET NULL"), nullable=True, index=True
    )
    root_id: Mapped[str | None] = mapped_column(
        String(32), ForeignKey("banners.id", ondelete="SET NULL"), nullable=True, index=True
    )
    version_number: Mapped[int] = mapped_column(Integer, default=1)
    edit_prompt: Mapped[str | None] = mapped_column(Text, nullable=True)


class StyleProfile(Base):
    """Style profile for prompt generation.

    Stores customizable style profiles that define art direction for banner generation.
    """

    __tablename__ = "style_profiles"

    key: Mapped[str] = mapped_column(String(32), primary_key=True)
    name: Mapped[str] = mapped_column(String(64))
    energy: Mapped[str] = mapped_column(Text)
    art_direction: Mapped[str] = mapped_column(Text)
    camera: Mapped[str] = mapped_column(Text)
    lighting: Mapped[str] = mapped_column(Text)
    grade: Mapped[str] = mapped_column(Text)
    texture: Mapped[str] = mapped_column(Text)
    composition: Mapped[str] = mapped_column(Text)
    graphics: Mapped[str] = mapped_column(Text)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)


engine = create_async_engine(
    settings.database_url,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)

async_session = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def init_db() -> None:
    """Initialize the database by creating all tables."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_session() -> AsyncIterator[AsyncSession]:
    """Yield an async database session for dependency injection."""
    async with async_session() as session:
        yield session
