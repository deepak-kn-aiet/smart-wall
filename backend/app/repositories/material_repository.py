from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.material import Material


class MaterialRepository:
    """Repository handling database operations for Material entity."""

    async def get_by_id(
        self, db: AsyncSession, material_id: UUID, include_inactive: bool = False
    ) -> Optional[Material]:
        """Fetch material by primary key UUID."""
        stmt = select(Material).where(Material.id == material_id)
        if not include_inactive:
            stmt = stmt.where(Material.is_active.is_(True))
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def list(
        self,
        db: AsyncSession,
        category: Optional[str] = None,
        search: Optional[str] = None,
        include_inactive: bool = False,
        page: int = 1,
        limit: int = 20,
    ) -> Tuple[List[Material], int]:
        """List material catalog items with category filter, search, and pagination."""
        base_query = select(Material)
        count_query = select(func.count(Material.id))

        if not include_inactive:
            base_query = base_query.where(Material.is_active.is_(True))
            count_query = count_query.where(Material.is_active.is_(True))

        if category:
            base_query = base_query.where(
                func.upper(Material.category) == category.strip().upper()
            )
            count_query = count_query.where(
                func.upper(Material.category) == category.strip().upper()
            )

        if search:
            search_pattern = f"%{search.strip()}%"
            search_filter = or_(
                Material.name.ilike(search_pattern),
                Material.category.ilike(search_pattern),
                Material.unit.ilike(search_pattern),
            )
            base_query = base_query.where(search_filter)
            count_query = count_query.where(search_filter)

        total_res = await db.execute(count_query)
        total = total_res.scalar_one()

        offset = (page - 1) * limit
        stmt = base_query.order_by(Material.name.asc()).offset(offset).limit(limit)
        result = await db.execute(stmt)
        materials = list(result.scalars().all())

        return materials, total

    async def create(self, db: AsyncSession, material: Material) -> Material:
        """Persist a new Material instance."""
        db.add(material)
        await db.commit()
        await db.refresh(material)
        return material


material_repository = MaterialRepository()
