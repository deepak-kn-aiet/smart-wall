from typing import List
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    LabourRoleNotFoundException,
    ProjectNotFoundException,
    ProjectWorkerNotFoundException,
)
from app.models.project_worker import ProjectWorker
from app.repositories.labour_role_repository import LabourRoleRepository, labour_role_repository
from app.repositories.project_repository import ProjectRepository, project_repository
from app.repositories.project_worker_repository import (
    ProjectWorkerRepository,
    project_worker_repository,
)
from app.schemas.project_worker import ProjectWorkerCreate, ProjectWorkerResponse, ProjectWorkerUpdate


class ProjectWorkerService:
    """Service orchestrating site/project worker allocations."""

    def __init__(
        self,
        project_repo: ProjectRepository = project_repository,
        role_repo: LabourRoleRepository = labour_role_repository,
        worker_repo: ProjectWorkerRepository = project_worker_repository,
    ):
        self.project_repo = project_repo
        self.role_repo = role_repo
        self.worker_repo = worker_repo

    async def _get_user_project(self, db: AsyncSession, user_id: UUID, project_id: UUID):
        project = await self.project_repo.get_by_id(db, project_id, user_id)
        if not project:
            raise ProjectNotFoundException("Project not found")
        return project

    async def _validate_role(self, db: AsyncSession, role_id: UUID):
        role = await self.role_repo.get_by_id(db, role_id)
        if not role:
            raise LabourRoleNotFoundException("Labour role not found")
        return role

    async def create_project_worker(
        self, db: AsyncSession, user_id: UUID, project_id: UUID, data: ProjectWorkerCreate
    ) -> ProjectWorkerResponse:
        await self._get_user_project(db, user_id, project_id)
        role = await self._validate_role(db, data.labour_role_id)

        worker = ProjectWorker(
            project_id=project_id,
            labour_role_id=data.labour_role_id,
            name=data.name,
            phone=data.phone,
        )
        created = await self.worker_repo.create(db, worker)

        res = ProjectWorkerResponse.model_validate(created)
        res.role_name = role.name
        return res

    async def get_project_worker(
        self, db: AsyncSession, user_id: UUID, project_id: UUID, worker_id: UUID
    ) -> ProjectWorkerResponse:
        await self._get_user_project(db, user_id, project_id)

        worker = await self.worker_repo.get_by_project_and_id(db, project_id, worker_id, user_id)
        if not worker:
            raise ProjectWorkerNotFoundException("Project worker not found")

        res = ProjectWorkerResponse.model_validate(worker)
        if worker.labour_role:
            res.role_name = worker.labour_role.name
        return res

    async def list_project_workers(
        self, db: AsyncSession, user_id: UUID, project_id: UUID
    ) -> List[ProjectWorkerResponse]:
        await self._get_user_project(db, user_id, project_id)
        workers = await self.worker_repo.list_by_project(db, project_id, user_id)

        items = []
        for w in workers:
            res = ProjectWorkerResponse.model_validate(w)
            if w.labour_role:
                res.role_name = w.labour_role.name
            items.append(res)

        return items

    async def update_project_worker(
        self,
        db: AsyncSession,
        user_id: UUID,
        project_id: UUID,
        worker_id: UUID,
        data: ProjectWorkerUpdate,
    ) -> ProjectWorkerResponse:
        await self._get_user_project(db, user_id, project_id)

        worker = await self.worker_repo.get_by_project_and_id(db, project_id, worker_id, user_id)
        if not worker:
            raise ProjectWorkerNotFoundException("Project worker not found")

        if data.labour_role_id is not None:
            await self._validate_role(db, data.labour_role_id)

        update_dict = data.model_dump(exclude_unset=True)
        updated = await self.worker_repo.update(db, worker, update_dict)

        # Refetch for relationship loading
        refetched = await self.worker_repo.get_by_project_and_id(db, project_id, worker_id, user_id)
        res = ProjectWorkerResponse.model_validate(refetched)
        if refetched and refetched.labour_role:
            res.role_name = refetched.labour_role.name
        return res

    async def delete_project_worker(
        self, db: AsyncSession, user_id: UUID, project_id: UUID, worker_id: UUID
    ) -> None:
        await self._get_user_project(db, user_id, project_id)

        worker = await self.worker_repo.get_by_project_and_id(db, project_id, worker_id, user_id)
        if not worker:
            raise ProjectWorkerNotFoundException("Project worker not found")

        await self.worker_repo.delete(db, worker)


project_worker_service = ProjectWorkerService()
