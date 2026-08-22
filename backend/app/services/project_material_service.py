from typing import List, Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    DuplicateProjectMaterialException,
    InvalidMaterialQuantityException,
    MaterialNotFoundException,
    ProjectMaterialNotFoundException,
    ProjectNotFoundException,
)
from app.models.project_material import ProjectMaterial
from app.repositories.material_repository import MaterialRepository, material_repository
from app.repositories.project_material_repository import (
    ProjectMaterialRepository,
    project_material_repository,
)
from app.repositories.project_repository import ProjectRepository, project_repository
from app.schemas.project_material import (
    ProjectMaterialCreate,
    ProjectMaterialListResponse,
    ProjectMaterialResponse,
    ProjectMaterialUpdate,
)


class ProjectMaterialService:
    """Service orchestrating site material delivery and consumption tracking for projects."""

    def __init__(
        self,
        pm_repo: ProjectMaterialRepository = project_material_repository,
        project_repo: ProjectRepository = project_repository,
        material_repo: MaterialRepository = material_repository,
    ):
        self.pm_repo = pm_repo
        self.project_repo = project_repo
        self.material_repo = material_repo

    def _to_response(self, pm: ProjectMaterial) -> ProjectMaterialResponse:
        """Construct response schema with material catalog metadata."""
        return ProjectMaterialResponse(
            id=pm.id,
            project_id=pm.project_id,
            material_id=pm.material_id,
            material_name=pm.material.name if pm.material else None,
            material_category=pm.material.category if pm.material else None,
            material_unit=pm.material.unit if pm.material else None,
            delivered_quantity=pm.delivered_quantity,
            consumed_quantity=pm.consumed_quantity,
            created_at=pm.created_at,
            updated_at=pm.updated_at,
        )

    async def create_project_material(
        self, db: AsyncSession, project_id: UUID, user_id: UUID, data: ProjectMaterialCreate
    ) -> ProjectMaterialResponse:
        """Record site material delivery and consumption for a project."""
        # 1. Validate project ownership
        project = await self.project_repo.get_by_id(db, project_id, user_id)
        if not project:
            raise ProjectNotFoundException("Project not found or access denied.")

        # 2. Validate material existence
        material = await self.material_repo.get_by_id(db, data.material_id)
        if not material:
            raise MaterialNotFoundException(f"Material with ID '{data.material_id}' not found.")

        # 3. Validate quantity rules
        if data.consumed_quantity > data.delivered_quantity:
            raise InvalidMaterialQuantityException(
                f"Consumed quantity ({data.consumed_quantity}) cannot exceed delivered quantity ({data.delivered_quantity})."
            )

        # 4. Check duplicate record for (project_id, material_id)
        existing = await self.pm_repo.get_by_project_and_material(
            db, project_id, data.material_id, user_id
        )
        if existing:
            raise DuplicateProjectMaterialException(
                "A material tracking record already exists for this material in the project."
            )

        # 5. Instantiate and save
        pm = ProjectMaterial(
            project_id=project_id,
            material_id=data.material_id,
            delivered_quantity=data.delivered_quantity,
            consumed_quantity=data.consumed_quantity,
        )
        saved = await self.pm_repo.create(db, pm)

        # Re-fetch with eager loaded material relation
        fetched = await self.pm_repo.get_by_id(db, saved.id, user_id)
        return self._to_response(fetched if fetched else saved)

    async def list_project_materials(
        self, db: AsyncSession, project_id: UUID, user_id: UUID
    ) -> ProjectMaterialListResponse:
        """List all material tracking records for a project."""
        project = await self.project_repo.get_by_id(db, project_id, user_id)
        if not project:
            raise ProjectNotFoundException("Project not found or access denied.")

        records = await self.pm_repo.list_by_project(db, project_id, user_id)
        items = [self._to_response(r) for r in records]
        return ProjectMaterialListResponse(items=items, total=len(items))

    async def get_project_material(
        self, db: AsyncSession, project_id: UUID, pm_id: UUID, user_id: UUID
    ) -> ProjectMaterialResponse:
        """Fetch a single project material tracking record by ID."""
        pm = await self.pm_repo.get_by_id(db, pm_id, user_id)
        if not pm or pm.project_id != project_id:
            raise ProjectMaterialNotFoundException(
                "Project material record not found or access denied."
            )
        return self._to_response(pm)

    async def update_project_material(
        self,
        db: AsyncSession,
        project_id: UUID,
        pm_id: UUID,
        user_id: UUID,
        data: ProjectMaterialUpdate,
    ) -> ProjectMaterialResponse:
        """Update quantities for a project material tracking record."""
        pm = await self.pm_repo.get_by_id(db, pm_id, user_id)
        if not pm or pm.project_id != project_id:
            raise ProjectMaterialNotFoundException(
                "Project material record not found or access denied."
            )

        new_delivered = (
            data.delivered_quantity
            if data.delivered_quantity is not None
            else pm.delivered_quantity
        )
        new_consumed = (
            data.consumed_quantity
            if data.consumed_quantity is not None
            else pm.consumed_quantity
        )

        if new_consumed > new_delivered:
            raise InvalidMaterialQuantityException(
                f"Consumed quantity ({new_consumed}) cannot exceed delivered quantity ({new_delivered})."
            )

        pm.delivered_quantity = new_delivered
        pm.consumed_quantity = new_consumed

        updated = await self.pm_repo.update(db, pm)
        return self._to_response(updated)

    async def delete_project_material(
        self, db: AsyncSession, project_id: UUID, pm_id: UUID, user_id: UUID
    ) -> None:
        """Delete a project material tracking record."""
        pm = await self.pm_repo.get_by_id(db, pm_id, user_id)
        if not pm or pm.project_id != project_id:
            raise ProjectMaterialNotFoundException(
                "Project material record not found or access denied."
            )

        await self.pm_repo.delete(db, pm)


project_material_service = ProjectMaterialService()
