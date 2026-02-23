from uuid import UUID

from fastapi import APIRouter

from app.api.deps import AuthDep, SessionDep, StorageDep
from app.api.v1.serializers import job_to_response
from app.jobs.queue import job_queue
from app.models.schemas import APIEnvelope, DetectRequest, JobResponse
from app.repositories.jobs import JobRepository
from app.repositories.projects import ProjectRepository
from app.services.detection import DetectionService

router = APIRouter(tags=["jobs"])


@router.post("/projects/{project_id}/jobs/detect", response_model=APIEnvelope[JobResponse])
async def queue_detect_job(
    project_id: UUID,
    payload: DetectRequest,
    auth: AuthDep,
    session: SessionDep,
    storage: StorageDep,
):
    service = DetectionService(session=session, storage=storage)
    job = await service.queue_detect_job(project_id=project_id, owner_id=auth.user_id, payload=payload)
    await job_queue.enqueue(job.id)
    return APIEnvelope(data=job_to_response(job))


@router.get("/jobs/{job_id}", response_model=APIEnvelope[JobResponse])
async def get_job(job_id: UUID, auth: AuthDep, session: SessionDep):
    jobs = JobRepository(session)
    projects = ProjectRepository(session)

    job = await jobs.get(job_id)
    if job is None:
        from app.core.errors import AppError

        raise AppError(status_code=404, code="JOB_NOT_FOUND", message="Job not found.")

    project = await projects.get_owned(project_id=job.project_id, owner_id=auth.user_id)
    if project is None:
        from app.core.errors import AppError

        raise AppError(status_code=404, code="JOB_NOT_FOUND", message="Job not found.")

    return APIEnvelope(data=job_to_response(job))
