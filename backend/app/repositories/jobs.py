from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.db import Job
from app.models.enums import JobStatus, JobType


class JobRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self,
        project_id: UUID,
        job_type: JobType,
        params: dict[str, object],
        created_by: str,
    ) -> Job:
        job = Job(
            project_id=project_id,
            type=job_type,
            status=JobStatus.QUEUED,
            params=params,
            created_by=created_by,
        )
        self.session.add(job)
        await self.session.flush()
        return job

    async def get(self, job_id: UUID) -> Job | None:
        result = await self.session.execute(select(Job).where(Job.id == job_id))
        return result.scalar_one_or_none()

    async def list_requeue_candidates(self) -> list[Job]:
        result = await self.session.execute(select(Job).where(Job.status == JobStatus.QUEUED))
        return list(result.scalars().all())

    async def list_stale_running(self) -> list[Job]:
        result = await self.session.execute(select(Job).where(Job.status == JobStatus.RUNNING))
        return list(result.scalars().all())

    async def mark_running(self, job: Job, progress_total: int) -> None:
        job.status = JobStatus.RUNNING
        job.progress_total = progress_total
        job.progress_current = 0
        job.error_message = None
        await self.session.flush()

    async def mark_progress(self, job: Job, progress_current: int, progress_total: int) -> None:
        job.progress_current = progress_current
        job.progress_total = progress_total
        await self.session.flush()

    async def mark_succeeded(self, job: Job) -> None:
        job.status = JobStatus.SUCCEEDED
        job.progress_current = job.progress_total
        job.error_message = None
        await self.session.flush()

    async def mark_failed(self, job: Job, message: str) -> None:
        job.status = JobStatus.FAILED
        job.error_message = message
        await self.session.flush()
