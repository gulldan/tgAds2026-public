"""Storage layer for database operations.

Provides async CRUD operations for banner and style profile persistence.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from .db import Banner, StyleProfile

if TYPE_CHECKING:
    import builtins
    from datetime import datetime


@dataclass(frozen=True)
class BannerCreate:
    """Data transfer object for creating new banner records."""

    id: str
    image_key: str
    image_url: str
    text: str
    style: str | None
    language: str
    prompt: str
    created_at: datetime
    # Versioning fields (optional for backwards compatibility)
    parent_id: str | None = None
    root_id: str | None = None
    version_number: int = 1
    edit_prompt: str | None = None


class BannerStore:
    """Repository for banner database operations."""

    async def add_many(self, session: AsyncSession, records: builtins.list[BannerCreate]) -> None:
        """Add multiple banner records to the database."""
        session.add_all([Banner(**record.__dict__) for record in records])
        await session.commit()

    async def get(self, session: AsyncSession, banner_id: str) -> Banner | None:
        """Get a banner by ID."""
        return await session.get(Banner, banner_id)

    async def list(
        self,
        session: AsyncSession,
        page: int,
        page_size: int,
        style: str | None,
        language: str | None,
        *,
        only_originals: bool = False,
    ) -> tuple[builtins.list[Banner], int]:
        """List banners with pagination and optional filters.

        Args:
            session: Database session.
            page: Page number (1-indexed).
            page_size: Number of items per page.
            style: Optional style filter.
            language: Optional language filter.
            only_originals: If True, only return original banners (not edits).
        """
        filters = []
        if style:
            filters.append(Banner.style == style)
        if language:
            filters.append(Banner.language == language)
        if only_originals:
            filters.append(Banner.parent_id.is_(None))

        count_stmt = select(func.count()).select_from(Banner)
        if filters:
            count_stmt = count_stmt.where(*filters)
        total = await session.scalar(count_stmt)
        if total is None:
            total = 0

        stmt = select(Banner).order_by(Banner.created_at.desc())
        if filters:
            stmt = stmt.where(*filters)
        stmt = stmt.offset((page - 1) * page_size).limit(page_size)

        result = await session.execute(stmt)
        banners = list(result.scalars().all())
        return banners, int(total)

    async def get_version_counts(self, session: AsyncSession, banner_ids: builtins.list[str]) -> dict[str, int]:
        """Get the total version count for each banner (as root).

        Args:
            session: Database session.
            banner_ids: List of banner IDs to get counts for.

        Returns:
            Dict mapping banner_id to total version count.
        """
        if not banner_ids:
            return {}

        # Count banners where root_id matches each banner_id
        stmt = select(Banner.root_id, func.count(Banner.id)).where(Banner.root_id.in_(banner_ids)).group_by(Banner.root_id)
        result = await session.execute(stmt)
        counts = {row[0]: row[1] for row in result.all()}

        # Each original banner counts as 1, plus any edits
        return {bid: counts.get(bid, 0) + 1 for bid in banner_ids}

    async def delete(self, session: AsyncSession, banner_id: str) -> Banner | None:
        """Delete a banner by ID, returning the deleted record."""
        banner = await session.get(Banner, banner_id)
        if not banner:
            return None
        await session.delete(banner)
        await session.commit()
        return banner

    async def get_version_chain(self, session: AsyncSession, banner_id: str) -> builtins.list[Banner]:
        """Get all versions in a banner's version chain.

        Given any banner ID in a chain, returns all versions from root to latest.
        """
        # First get the banner to find its root_id
        banner = await session.get(Banner, banner_id)
        if not banner:
            return []

        # Determine the root_id: if this banner has no root_id, it IS the root
        root_id = banner.root_id if banner.root_id else banner.id

        # Get all banners that share this root_id, plus the root itself
        stmt = select(Banner).where(or_(Banner.id == root_id, Banner.root_id == root_id)).order_by(Banner.version_number.desc())
        result = await session.execute(stmt)
        return list(result.scalars().all())

    async def get_next_version_number(self, session: AsyncSession, root_id: str) -> int:
        """Get the next version number for a given root banner.

        Args:
            session: Database session.
            root_id: The ID of the root/original banner.

        Returns:
            The next version number to use.
        """
        stmt = select(func.max(Banner.version_number)).where(or_(Banner.id == root_id, Banner.root_id == root_id))
        result = await session.scalar(stmt)
        return (result or 1) + 1


@dataclass(frozen=True)
class StyleProfileCreate:
    """Data transfer object for creating/updating style profile records."""

    key: str
    name: str
    energy: str
    art_direction: str
    camera: str
    lighting: str
    grade: str
    texture: str
    composition: str
    graphics: str
    updated_at: datetime


class StyleProfileStore:
    """Repository for style profile database operations."""

    async def upsert(self, session: AsyncSession, record: StyleProfileCreate) -> StyleProfile:
        """Create or update a style profile."""
        existing = await session.get(StyleProfile, record.key)
        if existing:
            for field, value in record.__dict__.items():
                setattr(existing, field, value)
            await session.commit()
            await session.refresh(existing)
            return existing
        profile = StyleProfile(**record.__dict__)
        session.add(profile)
        await session.commit()
        await session.refresh(profile)
        return profile

    async def get(self, session: AsyncSession, key: str) -> StyleProfile | None:
        """Get a style profile by key."""
        return await session.get(StyleProfile, key)

    async def list_all(self, session: AsyncSession) -> builtins.list[StyleProfile]:
        """List all style profiles ordered by key."""
        stmt = select(StyleProfile).order_by(StyleProfile.key)
        result = await session.execute(stmt)
        return list(result.scalars().all())

    async def delete(self, session: AsyncSession, key: str) -> StyleProfile | None:
        """Delete a style profile by key, returning the deleted record."""
        profile = await session.get(StyleProfile, key)
        if not profile:
            return None
        await session.delete(profile)
        await session.commit()
        return profile
