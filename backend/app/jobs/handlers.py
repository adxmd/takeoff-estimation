import logging
from uuid import UUID

from app.core.database import AsyncSessionFactory
from app.core.errors import AppError
from app.models.enums import JobStatus, JobType
from app.repositories.jobs import JobRepository
from app.services.detection import DetectionService
from app.services.projects import ProjectService
from app.services.storage import get_storage_service


logger = logging.getLogger(__name__)


async def process_job(job_id: UUID) -> None:
    async with AsyncSessionFactory() as session:
        jobs = JobRepository(session)
        job = await jobs.get(job_id)
        if job is None:
            logger.warning("job_not_found", extra={"job_id": str(job_id)})
            return

        if job.status not in {JobStatus.QUEUED, JobStatus.RUNNING}:
            return

        storage = get_storage_service()

        try:
            if job.type == JobType.INGEST:
                service = ProjectService(session=session, storage=storage)
                await service.execute_ingest_job(job)
            elif job.type == JobType.DETECT:
                service = DetectionService(session=session, storage=storage)
                await service.execute_detect_job(job)
            else:
                raise AppError(
                    status_code=400,
                    code="UNSUPPORTED_JOB_TYPE",
                    message=f"Unsupported job type {job.type}",
                )
        except AppError as exc:
            if job.type == JobType.INGEST:
                service = ProjectService(session=session, storage=storage)
                await service.fail_ingest_job(job=job, message=exc.message)
            else:
                await jobs.mark_failed(job=job, message=exc.message)
                await session.commit()
        except Exception as exc:  # noqa: BLE001
            message = f"Unhandled worker exception: {exc.__class__.__name__}"
            if job.type == JobType.INGEST:
                service = ProjectService(session=session, storage=storage)
                await service.fail_ingest_job(job=job, message=message)
            else:
                await jobs.mark_failed(job=job, message=message)
                await session.commit()
            logger.exception("job_unhandled_exception", extra={"job_id": str(job_id)})


async def recover_jobs() -> list[UUID]:
    async with AsyncSessionFactory() as session:
        jobs = JobRepository(session)
        stale_running = await jobs.list_stale_running()

        for job in stale_running:
            await jobs.mark_failed(job=job, message="Worker restarted while job was running.")

        queued = await jobs.list_requeue_candidates()
        queued_ids = [job.id for job in queued]
        await session.commit()

    return queued_ids
