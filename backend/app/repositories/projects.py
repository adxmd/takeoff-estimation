from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.db import Project
from app.models.enums import ProjectStatus


class ProjectRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, owner_id: str, name: str, pdf_path: str) -> Project:
        project = Project(owner_id=owner_id, name=name, pdf_path=pdf_path, status=ProjectStatus.DRAFT)
        self.session.add(project)
        await self.session.flush()
        return project

    async def list_owned(self, owner_id: str) -> list[Project]:
        result = await self.session.execute(
            select(Project).where(Project.owner_id == owner_id).order_by(Project.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_owned(self, project_id: UUID, owner_id: str) -> Project | None:
        result = await self.session.execute(
            select(Project).where(Project.id == project_id, Project.owner_id == owner_id)
        )
        return result.scalar_one_or_none()

    async def set_status(self, project: Project, status: ProjectStatus) -> None:
        project.status = status
        await self.session.flush()

    async def set_page_count(self, project: Project, page_count: int) -> None:
        project.page_count = page_count
        await self.session.flush()

    async def delete(self, project: Project) -> None:
        await self.session.delete(project)
        await self.session.flush()
