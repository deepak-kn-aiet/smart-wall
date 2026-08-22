from typing import List, Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    DuplicateProjectLabourException,
    InvalidLabourRateRelationshipException,
    LabourRateNotFoundException,
    LabourRoleNotFoundException,
    LabourWorkTypeNotFoundException,
    ProjectLabourNotFoundException,
    ProjectNotFoundException,
)
from app.models.project_labour import ProjectLabour
from app.repositories.labour_rate_repository import LabourRateRepository, labour_rate_repository
from app.repositories.labour_role_repository import LabourRoleRepository, labour_role_repository
from app.repositories.labour_work_type_repository import (
    LabourWorkTypeRepository,
    labour_work_type_repository,
)
from app.repositories.project_labour_repository import (
    ProjectLabourRepository,
    project_labour_repository,
)
from app.repositories.project_repository import ProjectRepository, project_repository
from app.schemas.project_labour import (
    ProjectLabourCreate,
    ProjectLabourListResponse,
    ProjectLabourResponse,
    ProjectLabourUpdate,
)


class ProjectLabourService:
    """Service orchestrating site labour assignment tracking for projects."""

    def __init__(
        self,
        pl_repo: ProjectLabourRepository = project_labour_repository,
        project_repo: ProjectRepository = project_repository,
        role_repo: LabourRoleRepository = labour_role_repository,
        work_type_repo: LabourWorkTypeRepository = labour_work_type_repository,
        rate_repo: LabourRateRepository = labour_rate_repository,
    ):
        self.pl_repo = pl_repo
        self.project_repo = project_repo
        self.role_repo = role_repo
        self.work_type_repo = work_type_repo
        self.rate_repo = rate_repo

    def _to_response(self, pl: ProjectLabour) -> ProjectLabourResponse:
        """Construct response schema with labour catalog metadata."""
        return ProjectLabourResponse(
            id=pl.id,
            project_id=pl.project_id,
            labour_role_id=pl.labour_role_id,
            work_type_id=pl.work_type_id,
            labour_rate_id=pl.labour_rate_id,
            role_name=pl.labour_role.name if pl.labour_role else None,
            work_type_name=pl.work_type.name if pl.work_type else None,
            rate_amount=float(pl.labour_rate.rate) if pl.labour_rate and pl.labour_rate.rate is not None else None,
            rate_unit=pl.labour_rate.unit if pl.labour_rate else None,
            planned_quantity=pl.planned_quantity,
            created_at=pl.created_at,
            updated_at=pl.updated_at,
        )

    async def create_project_labour(
        self, db: AsyncSession, project_id: UUID, user_id: UUID, data: ProjectLabourCreate
    ) -> ProjectLabourResponse:
        """Record a site labour assignment requirement for a project."""
        # 1. Validate project ownership
        project = await self.project_repo.get_by_id(db, project_id, user_id)
        if not project:
            raise ProjectNotFoundException("Project not found or access denied.")

        # 2. Validate labour role
        role = await self.role_repo.get_by_id(db, data.labour_role_id)
        if not role:
            raise LabourRoleNotFoundException(f"Labour role with ID '{data.labour_role_id}' not found.")

        # 3. Validate work type
        work_type = await self.work_type_repo.get_by_id(db, data.work_type_id)
        if not work_type:
            raise LabourWorkTypeNotFoundException(f"Labour work type with ID '{data.work_type_id}' not found.")

        # 4. Validate labour rate
        rate = await self.rate_repo.get_by_id(db, data.labour_rate_id)
        if not rate:
            raise LabourRateNotFoundException(f"Labour rate with ID '{data.labour_rate_id}' not found.")

        # 5. Validate rate relationship (rate must match role and work type)
        if rate.labour_role_id != data.labour_role_id or rate.work_type_id != data.work_type_id:
            raise InvalidLabourRateRelationshipException(
                "Labour rate does not match the specified labour role and work type."
            )

        # 6. Check duplicate assignment
        existing = await self.pl_repo.get_by_project_and_assignment(
            db,
            project_id,
            data.labour_role_id,
            data.work_type_id,
            data.labour_rate_id,
            user_id,
        )
        if existing:
            raise DuplicateProjectLabourException(
                "A project labour assignment already exists for this role, work type, and rate."
            )

        # 7. Instantiate and save
        pl = ProjectLabour(
            project_id=project_id,
            labour_role_id=data.labour_role_id,
            work_type_id=data.work_type_id,
            labour_rate_id=data.labour_rate_id,
            planned_quantity=data.planned_quantity,
        )
        saved = await self.pl_repo.create(db, pl)

        # Re-fetch with eager loaded catalog relations
        fetched = await self.pl_repo.get_by_id(db, saved.id, user_id)
        return self._to_response(fetched if fetched else saved)

    async def list_project_labour(
        self, db: AsyncSession, project_id: UUID, user_id: UUID
    ) -> ProjectLabourListResponse:
        """List all labour assignment records for a project."""
        project = await self.project_repo.get_by_id(db, project_id, user_id)
        if not project:
            raise ProjectNotFoundException("Project not found or access denied.")

        records = await self.pl_repo.list_by_project(db, project_id, user_id)
        items = [self._to_response(r) for r in records]
        return ProjectLabourListResponse(items=items, total=len(items))

    async def get_project_labour(
        self, db: AsyncSession, project_id: UUID, pl_id: UUID, user_id: UUID
    ) -> ProjectLabourResponse:
        """Fetch a single project labour assignment record by ID."""
        pl = await self.pl_repo.get_by_id(db, pl_id, user_id)
        if not pl or pl.project_id != project_id:
            raise ProjectLabourNotFoundException(
                "Project labour record not found or access denied."
            )
        return self._to_response(pl)

    async def update_project_labour(
        self,
        db: AsyncSession,
        project_id: UUID,
        pl_id: UUID,
        user_id: UUID,
        data: ProjectLabourUpdate,
    ) -> ProjectLabourResponse:
        """Update planned quantity for a project labour record."""
        pl = await self.pl_repo.get_by_id(db, pl_id, user_id)
        if not pl or pl.project_id != project_id:
            raise ProjectLabourNotFoundException(
                "Project labour record not found or access denied."
            )

        if data.planned_quantity is not None:
            pl.planned_quantity = data.planned_quantity

        updated = await self.pl_repo.update(db, pl)
        return self._to_response(updated)

    async def delete_project_labour(
        self, db: AsyncSession, project_id: UUID, pl_id: UUID, user_id: UUID
    ) -> None:
        """Delete a project labour assignment record."""
        pl = await self.pl_repo.get_by_id(db, pl_id, user_id)
        if not pl or pl.project_id != project_id:
            raise ProjectLabourNotFoundException(
                "Project labour record not found or access denied."
            )

        await self.pl_repo.delete(db, pl)


project_labour_service = ProjectLabourService()
