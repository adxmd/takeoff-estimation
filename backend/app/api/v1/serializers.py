from app.models.db import Job, Marker, Project, ProjectPage, Symbol
from app.models.schemas import (
    BBox,
    JobResponse,
    MarkerResponse,
    ProjectPageResponse,
    ProjectResponse,
    SymbolResponse,
)


def project_to_response(project: Project) -> ProjectResponse:
    return ProjectResponse.model_validate(project, from_attributes=True)


def page_to_response(page: ProjectPage) -> ProjectPageResponse:
    return ProjectPageResponse.model_validate(page, from_attributes=True)


def symbol_to_response(symbol: Symbol) -> SymbolResponse:
    return SymbolResponse.model_validate(symbol, from_attributes=True)


def job_to_response(job: Job) -> JobResponse:
    return JobResponse.model_validate(job, from_attributes=True)


def marker_to_response(marker: Marker) -> MarkerResponse:
    return MarkerResponse(
        id=marker.id,
        project_id=marker.project_id,
        page_id=marker.page_id,
        symbol_id=marker.symbol_id,
        source=marker.source,
        bbox=BBox(**marker.bbox),
        confidence=marker.confidence,
        run_id=marker.run_id,
        is_active=marker.is_active,
        created_by=marker.created_by,
        created_at=marker.created_at,
    )
