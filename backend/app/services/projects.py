import logging
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.errors import AppError
from app.models.db import Job
from app.models.enums import JobStatus, JobType, ProjectStatus
from app.repositories.jobs import JobRepository
from app.repositories.pages import PageRepository
from app.repositories.projects import ProjectRepository
from app.repositories.symbols import SymbolRepository
from app.services.pdf import PDFService
from app.services.storage import StorageService

logger = logging.getLogger(__name__)


class ProjectService:
    def __init__(self, session: AsyncSession, storage: StorageService) -> None:
        self.session = session
        self.storage = storage
        self.projects = ProjectRepository(session)
        self.pages = PageRepository(session)
        self.symbols = SymbolRepository(session)
        self.jobs = JobRepository(session)
        self.pdf_service = PDFService()

    async def create_project(self, owner_id: str, name: str, pdf_path: str):
        project = await self.projects.create(owner_id=owner_id, name=name, pdf_path=pdf_path)
        await self.session.commit()
        await self.session.refresh(project)
        return project

    async def list_projects(self, owner_id: str):
        return await self.projects.list_owned(owner_id)

    async def get_owned_project(self, project_id: UUID, owner_id: str):
        project = await self.projects.get_owned(project_id=project_id, owner_id=owner_id)
        if project is None:
            raise AppError(status_code=404, code="PROJECT_NOT_FOUND", message="Project not found.")
        return project

    async def list_pages(self, project_id: UUID, owner_id: str):
        await self.get_owned_project(project_id=project_id, owner_id=owner_id)
        return await self.pages.list_by_project(project_id)

    async def queue_ingest_job(
        self,
        project_id: UUID,
        owner_id: str,
        pdf_path: str,
        dpi: int,
    ) -> Job:
        project = await self.get_owned_project(project_id=project_id, owner_id=owner_id)
        project.pdf_path = pdf_path

        job = await self.jobs.create(
            project_id=project_id,
            job_type=JobType.INGEST,
            created_by=owner_id,
            params={"pdf_path": pdf_path, "dpi": dpi},
        )
        await self.session.commit()
        await self.session.refresh(job)
        return job

    async def delete_project(self, project_id: UUID, owner_id: str) -> None:
        project = await self.get_owned_project(project_id=project_id, owner_id=owner_id)

        pages = await self.pages.list_by_project(project.id)
        symbols = await self.symbols.list_all_by_project(project.id)
        paths_to_delete = [project.pdf_path]
        paths_to_delete.extend(page.full_image_path for page in pages)
        paths_to_delete.extend(page.display_image_path for page in pages)
        paths_to_delete.extend(symbol.template_path for symbol in symbols)

        await self.projects.delete(project)
        await self.session.commit()

        unique_paths = sorted(set(path for path in paths_to_delete if path))
        if not unique_paths:
            return

        try:
            await self.storage.delete_paths(unique_paths)
        except AppError:
            logger.warning(
                "project_storage_cleanup_failed",
                extra={"project_id": str(project_id), "path_count": len(unique_paths)},
            )

    async def execute_ingest_job(self, job: Job) -> None:
        project = await self.projects.get_owned(project_id=job.project_id, owner_id=job.created_by)
        if project is None:
            raise AppError(
                status_code=404,
                code="PROJECT_NOT_FOUND",
                message="Project not found while executing ingest job.",
            )

        params = job.params
        raw_pdf_path = params.get("pdf_path")
        raw_dpi = params.get("dpi")
        if not isinstance(raw_pdf_path, str) or not isinstance(raw_dpi, int):
            raise AppError(status_code=400, code="INVALID_JOB_PARAMS", message="Invalid ingest job params.")

        await self.jobs.mark_running(job=job, progress_total=1)
        await self.projects.set_status(project=project, status=ProjectStatus.DRAFT)
        await self.session.commit()

        pdf_bytes = await self.storage.download_bytes(raw_pdf_path)
        rendered_pages = self.pdf_service.render_pdf(pdf_bytes=pdf_bytes, dpi=raw_dpi)

        if len(rendered_pages) > settings.max_pages_per_project:
            raise AppError(
                status_code=400,
                code="PAGE_LIMIT_EXCEEDED",
                message=f"Project exceeds max pages ({settings.max_pages_per_project}).",
                details={"page_count": len(rendered_pages)},
            )

        await self.jobs.mark_progress(job=job, progress_current=0, progress_total=max(len(rendered_pages), 1))
        await self.session.commit()

        saved_pages: list[dict[str, int | str]] = []
        for index, page in enumerate(rendered_pages, start=1):
            user_prefix = project.owner_id
            full_path = f"{user_prefix}/projects/{project.id}/pages/{page.page_number:04d}_full.png"
            display_path = (
                f"{user_prefix}/projects/{project.id}/pages/{page.page_number:04d}_display.png"
            )

            await self.storage.upload_bytes(full_path, page.full_png, "image/png")
            await self.storage.upload_bytes(display_path, page.display_png, "image/png")

            saved_pages.append(
                {
                    "page_number": page.page_number,
                    "full_image_path": full_path,
                    "display_image_path": display_path,
                    "width": page.width,
                    "height": page.height,
                }
            )

            await self.jobs.mark_progress(job=job, progress_current=index, progress_total=len(rendered_pages))
            await self.session.commit()

        await self.pages.replace_pages(project_id=project.id, pages=saved_pages)
        await self.projects.set_page_count(project=project, page_count=len(saved_pages))
        await self.projects.set_status(project=project, status=ProjectStatus.READY)
        await self.jobs.mark_succeeded(job)
        await self.session.commit()

    async def fail_ingest_job(self, job: Job, message: str) -> None:
        project = await self.projects.get_owned(project_id=job.project_id, owner_id=job.created_by)
        if project is not None:
            await self.projects.set_status(project=project, status=ProjectStatus.ERROR)
        await self.jobs.mark_failed(job=job, message=message)
        await self.session.commit()
