from uuid import UUID

from fastapi import APIRouter

from app.api.deps import AuthDep, SessionDep, StorageDep
from app.api.v1.serializers import page_to_response, project_to_response
from app.jobs.queue import job_queue
from app.models.schemas import (
    APIEnvelope,
    EffectiveMarkerResponse,
    IngestRequest,
    JobResponse,
    ProjectCreateRequest,
    ProjectDeleteResponse,
    ProjectPageResponse,
    ProjectResponse,
)
from app.services.markers import MarkerService
from app.services.projects import ProjectService

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("", response_model=APIEnvelope[ProjectResponse])
async def create_project(payload: ProjectCreateRequest, auth: AuthDep, session: SessionDep, storage: StorageDep):
    service = ProjectService(session=session, storage=storage)
    project = await service.create_project(owner_id=auth.user_id, name=payload.name, pdf_path=payload.pdf_path)
    return APIEnvelope(data=project_to_response(project))


@router.get("", response_model=APIEnvelope[list[ProjectResponse]])
async def list_projects(auth: AuthDep, session: SessionDep, storage: StorageDep):
    service = ProjectService(session=session, storage=storage)
    projects = await service.list_projects(owner_id=auth.user_id)
    return APIEnvelope(data=[project_to_response(project) for project in projects])


@router.delete("/{project_id}", response_model=APIEnvelope[ProjectDeleteResponse])
async def delete_project(project_id: UUID, auth: AuthDep, session: SessionDep, storage: StorageDep):
    service = ProjectService(session=session, storage=storage)
    await service.delete_project(project_id=project_id, owner_id=auth.user_id)
    return APIEnvelope(data=ProjectDeleteResponse(project_id=project_id))


@router.get("/{project_id}/pages", response_model=APIEnvelope[list[ProjectPageResponse]])
async def list_pages(project_id: UUID, auth: AuthDep, session: SessionDep, storage: StorageDep):
    service = ProjectService(session=session, storage=storage)
    pages = await service.list_pages(project_id=project_id, owner_id=auth.user_id)
    return APIEnvelope(data=[page_to_response(page) for page in pages])


@router.post("/{project_id}/ingest", response_model=APIEnvelope[JobResponse])
async def queue_ingest(project_id: UUID, payload: IngestRequest, auth: AuthDep, session: SessionDep, storage: StorageDep):
    service = ProjectService(session=session, storage=storage)
    job = await service.queue_ingest_job(
        project_id=project_id,
        owner_id=auth.user_id,
        pdf_path=payload.pdf_path,
        dpi=payload.dpi,
    )
    await job_queue.enqueue(job.id)
    return APIEnvelope(data=JobResponse.model_validate(job, from_attributes=True))


@router.get("/{project_id}/effective-markers", response_model=APIEnvelope[list[EffectiveMarkerResponse]])
async def list_effective_markers(
    project_id: UUID,
    auth: AuthDep,
    session: SessionDep,
    page_number: int | None = None,
):
    service = MarkerService(session)
    markers = await service.list_effective_markers(
        project_id=project_id,
        owner_id=auth.user_id,
        page_number=page_number,
    )
    rows = [
        EffectiveMarkerResponse(
            page_id=item.page_id,
            symbol_id=item.symbol_id,
            marker_id=item.id,
            source=item.source,
            bbox=item.bbox,
            confidence=item.confidence,
        )
        for item in markers
    ]
    return APIEnvelope(data=rows)
