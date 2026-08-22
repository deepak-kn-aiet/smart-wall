from datetime import datetime, timezone
from typing import List
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    ConstructionStageNotFoundException,
    InvalidStageTransitionException,
    ProjectNotFoundException,
    SequentialStageViolationException,
)
from app.models.construction_stage import ConstructionStageStatus
from app.repositories.construction_stage_repository import (
    ConstructionStageRepository,
    construction_stage_repository,
)
from app.repositories.project_repository import ProjectRepository, project_repository
from app.schemas.construction_stage import (
    ConstructionStageListResponse,
    ConstructionStageResponse,
)
from app.schemas.project_progress import ProjectProgressSummaryResponse


class ConstructionStageService:
    """Service orchestrating construction stage progression, status transitions, and sequential constraints."""

    def __init__(
        self,
        stage_repo: ConstructionStageRepository = construction_stage_repository,
        project_repo: ProjectRepository = project_repository,
    ):
        self.stage_repo = stage_repo
        self.project_repo = project_repo

    async def get_project_stages(
        self, db: AsyncSession, project_id: UUID, user_id: UUID
    ) -> ConstructionStageListResponse:
        """List all construction stages for a project owned by user_id."""
        project = await self.project_repo.get_by_id(db, project_id, user_id)
        if not project:
            raise ProjectNotFoundException("Project not found or access denied.")

        stages = await self.stage_repo.list_by_project(db, project_id, user_id)
        items = [ConstructionStageResponse.model_validate(s) for s in stages]
        return ConstructionStageListResponse(items=items, total=len(items))

    async def get_stage(
        self, db: AsyncSession, stage_id: UUID, user_id: UUID
    ) -> ConstructionStageResponse:
        """Retrieve details of a single construction stage."""
        stage = await self.stage_repo.get_by_id(db, stage_id, user_id)
        if not stage:
            raise ConstructionStageNotFoundException(
                "Construction stage not found or access denied."
            )
        return ConstructionStageResponse.model_validate(stage)

    async def start_stage(
        self, db: AsyncSession, stage_id: UUID, user_id: UUID
    ) -> ConstructionStageResponse:
        """Transition stage from PENDING to IN_PROGRESS, enforcing sequential ordering."""
        stage = await self.stage_repo.get_by_id(db, stage_id, user_id)
        if not stage:
            raise ConstructionStageNotFoundException(
                "Construction stage not found or access denied."
            )

        if stage.status != ConstructionStageStatus.PENDING:
            raise InvalidStageTransitionException(
                f"Cannot start stage in '{stage.status.value}' status. Only PENDING stages can be started."
            )

        # Enforce sequential rule: all previous stages must be COMPLETED
        all_stages = await self.stage_repo.list_by_project(
            db, stage.project_id, user_id
        )
        for prev_stage in all_stages:
            if (
                prev_stage.sequence < stage.sequence
                and prev_stage.status != ConstructionStageStatus.COMPLETED
            ):
                raise SequentialStageViolationException(
                    f"Cannot start stage '{stage.stage.value}' (sequence {stage.sequence}) "
                    f"because previous stage '{prev_stage.stage.value}' (sequence {prev_stage.sequence}) "
                    f"is in '{prev_stage.status.value}' status."
                )

        stage.status = ConstructionStageStatus.IN_PROGRESS
        stage.started_at = datetime.now(timezone.utc)

        updated = await self.stage_repo.update(db, stage)
        return ConstructionStageResponse.model_validate(updated)

    async def complete_stage(
        self, db: AsyncSession, stage_id: UUID, user_id: UUID
    ) -> ConstructionStageResponse:
        """Transition stage from IN_PROGRESS to COMPLETED."""
        stage = await self.stage_repo.get_by_id(db, stage_id, user_id)
        if not stage:
            raise ConstructionStageNotFoundException(
                "Construction stage not found or access denied."
            )

        if stage.status != ConstructionStageStatus.IN_PROGRESS:
            raise InvalidStageTransitionException(
                f"Cannot complete stage in '{stage.status.value}' status. Only IN_PROGRESS stages can be completed."
            )

        stage.status = ConstructionStageStatus.COMPLETED
        stage.completed_at = datetime.now(timezone.utc)

        updated = await self.stage_repo.update(db, stage)
        return ConstructionStageResponse.model_validate(updated)

    async def get_progress_summary(
        self, db: AsyncSession, project_id: UUID, user_id: UUID
    ) -> ProjectProgressSummaryResponse:
        """Derive read-only project progress summary from existing construction stages."""
        project = await self.project_repo.get_by_id(db, project_id, user_id)
        if not project:
            raise ProjectNotFoundException("Project not found or access denied.")

        stages = await self.stage_repo.list_by_project(db, project_id, user_id)
        total_stages = len(stages)
        completed_stages = sum(
            1 for s in stages if s.status == ConstructionStageStatus.COMPLETED
        )

        # Current stage: first IN_PROGRESS stage, or if none, first PENDING stage.
        # If all stages are COMPLETED or zero stages exist, current_stage is None.
        curr_stage = next(
            (s for s in stages if s.status == ConstructionStageStatus.IN_PROGRESS),
            None,
        )
        if not curr_stage:
            curr_stage = next(
                (s for s in stages if s.status == ConstructionStageStatus.PENDING),
                None,
            )

        current_stage_resp = (
            ConstructionStageResponse.model_validate(curr_stage)
            if curr_stage
            else None
        )

        return ProjectProgressSummaryResponse(
            project_id=project_id,
            total_stages=total_stages,
            completed_stages=completed_stages,
            current_stage=current_stage_resp,
        )


construction_stage_service = ConstructionStageService()
