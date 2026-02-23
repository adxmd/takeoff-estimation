from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.db import ProjectPage


class PageRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def replace_pages(
        self,
        project_id: UUID,
        pages: list[dict[str, int | str]],
    ) -> list[ProjectPage]:
        await self.session.execute(delete(ProjectPage).where(ProjectPage.project_id == project_id))

        page_rows: list[ProjectPage] = []
        for item in pages:
            row = ProjectPage(
                project_id=project_id,
                page_number=int(item["page_number"]),
                full_image_path=str(item["full_image_path"]),
                display_image_path=str(item["display_image_path"]),
                width=int(item["width"]),
                height=int(item["height"]),
            )
            self.session.add(row)
            page_rows.append(row)

        await self.session.flush()
        return page_rows

    async def list_by_project(self, project_id: UUID) -> list[ProjectPage]:
        result = await self.session.execute(
            select(ProjectPage)
            .where(ProjectPage.project_id == project_id)
            .order_by(ProjectPage.page_number.asc())
        )
        return list(result.scalars().all())

    async def get_by_id(self, page_id: UUID) -> ProjectPage | None:
        result = await self.session.execute(select(ProjectPage).where(ProjectPage.id == page_id))
        return result.scalar_one_or_none()

    async def get_by_page_numbers(self, project_id: UUID, page_numbers: list[int]) -> list[ProjectPage]:
        result = await self.session.execute(
            select(ProjectPage)
            .where(ProjectPage.project_id == project_id, ProjectPage.page_number.in_(page_numbers))
            .order_by(ProjectPage.page_number.asc())
        )
        return list(result.scalars().all())
