from math import ceil
from typing import List, Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    BuildingNotFoundException,
    CustomerNotFoundException,
    InvalidProjectRelationshipException,
    ProjectDuplicateException,
    ProjectNotFoundException,
    QuotationNotAcceptedException,
    QuotationNotFoundException,
)
from app.models.construction_stage import (
    ConstructionStage,
    ConstructionStageStatus,
    ConstructionStageType,
)
from app.models.project import Project, ProjectStatus
from app.models.quotation import QuotationStatus
from app.repositories.building_repository import BuildingRepository, building_repository
from app.repositories.construction_stage_repository import (
    ConstructionStageRepository,
    construction_stage_repository,
)
from app.repositories.customer_repository import CustomerRepository, customer_repository
from app.repositories.project_repository import ProjectRepository, project_repository
from app.repositories.quotation_repository import QuotationRepository, quotation_repository
from app.schemas.project import (
    ProjectCreate,
    ProjectListResponse,
    ProjectResponse,
    ProjectUpdate,
)


class ProjectService:
    """Service orchestrating Project foundation lifecycle and business validation."""

    def __init__(
        self,
        project_repo: ProjectRepository = project_repository,
        customer_repo: CustomerRepository = customer_repository,
        building_repo: BuildingRepository = building_repository,
        quotation_repo: QuotationRepository = quotation_repository,
        stage_repo: ConstructionStageRepository = construction_stage_repository,
    ):
        self.project_repo = project_repo
        self.customer_repo = customer_repo
        self.building_repo = building_repo
        self.quotation_repo = quotation_repo
        self.stage_repo = stage_repo

    async def create_project(
        self, db: AsyncSession, user_id: UUID, data: ProjectCreate
    ) -> ProjectResponse:
        """Create a new project foundation instance from an ACCEPTED quotation and initialize construction stages."""
        # 1. Validate Customer ownership
        customer = await self.customer_repo.get_by_id(db, data.customer_id, user_id)
        if not customer:
            raise CustomerNotFoundException("Customer not found or access denied.")

        # 2. Validate Building ownership & relationship
        building = await self.building_repo.get_by_id(db, data.building_id, user_id)
        if not building:
            raise BuildingNotFoundException("Building not found or access denied.")

        if building.customer_id != data.customer_id:
            raise InvalidProjectRelationshipException(
                "Specified building does not belong to the selected customer."
            )

        # 3. Validate Quotation ownership & relationship
        quotation = await self.quotation_repo.get_by_id(db, data.quotation_id, user_id)
        if not quotation:
            raise QuotationNotFoundException("Quotation not found or access denied.")

        if quotation.customer_id != data.customer_id:
            raise InvalidProjectRelationshipException(
                "Specified quotation does not belong to the selected customer."
            )

        # 4. Check quotation status is ACCEPTED
        if quotation.status != QuotationStatus.ACCEPTED:
            raise QuotationNotAcceptedException(
                f"Projects can only be created from ACCEPTED quotations (current status: {quotation.status.value})."
            )

        # 5. Check duplicate project for quotation
        existing_project = await self.project_repo.get_by_quotation_id(
            db, data.quotation_id, user_id
        )
        if existing_project:
            raise ProjectDuplicateException(
                "A project has already been created for this accepted quotation."
            )

        # 6. Instantiate & save Project
        project = Project(
            name=data.name,
            customer_id=data.customer_id,
            building_id=data.building_id,
            quotation_id=data.quotation_id,
            user_id=user_id,
            status=ProjectStatus.PLANNING,
        )

        saved = await self.project_repo.create(db, project)

        # 7. Automatically initialize standard 7 construction stages
        standard_stage_types = [
            ConstructionStageType.PLANNING,
            ConstructionStageType.SITE_PREPARATION,
            ConstructionStageType.SURFACE_PRIMING,
            ConstructionStageType.FIRST_COAT,
            ConstructionStageType.SECOND_COAT,
            ConstructionStageType.INSPECTION,
            ConstructionStageType.COMPLETED,
        ]
        stages = [
            ConstructionStage(
                project_id=saved.id,
                stage=stage_type,
                sequence=idx + 1,
                status=ConstructionStageStatus.PENDING,
            )
            for idx, stage_type in enumerate(standard_stage_types)
        ]
        await self.stage_repo.create_all(db, stages)

        return ProjectResponse.model_validate(saved)

    async def get_project(
        self, db: AsyncSession, project_id: UUID, user_id: UUID
    ) -> ProjectResponse:
        """Retrieve project by ID for authenticated user."""
        project = await self.project_repo.get_by_id(db, project_id, user_id)
        if not project:
            raise ProjectNotFoundException("Project not found or access denied.")
        return ProjectResponse.model_validate(project)

    async def list_projects(
        self,
        db: AsyncSession,
        user_id: UUID,
        customer_id: Optional[UUID] = None,
        building_id: Optional[UUID] = None,
        page: int = 1,
        limit: int = 20,
    ) -> ProjectListResponse:
        """List projects for user with optional filters and pagination."""
        projects, total = await self.project_repo.list_by_user(
            db,
            user_id=user_id,
            customer_id=customer_id,
            building_id=building_id,
            page=page,
            limit=limit,
        )
        pages = ceil(total / limit) if total > 0 else 1
        items = [ProjectResponse.model_validate(p) for p in projects]

        return ProjectListResponse(
            items=items,
            total=total,
            page=page,
            limit=limit,
            pages=pages,
        )

    async def update_project(
        self, db: AsyncSession, project_id: UUID, user_id: UUID, data: ProjectUpdate
    ) -> ProjectResponse:
        """Update a project instance."""
        project = await self.project_repo.get_by_id(db, project_id, user_id)
        if not project:
            raise ProjectNotFoundException("Project not found or access denied.")

        if data.name is not None:
            project.name = data.name

        updated = await self.project_repo.update(db, project)
        return ProjectResponse.model_validate(updated)

    async def delete_project(
        self, db: AsyncSession, project_id: UUID, user_id: UUID
    ) -> None:
        """Delete a project instance."""
        project = await self.project_repo.get_by_id(db, project_id, user_id)
        if not project:
            raise ProjectNotFoundException("Project not found or access denied.")

        await self.project_repo.delete(db, project)


project_service = ProjectService()
