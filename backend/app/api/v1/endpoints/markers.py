from uuid import UUID

from fastapi import APIRouter

from app.api.deps import AuthDep, SessionDep
from app.api.v1.serializers import marker_to_response
from app.models.schemas import APIEnvelope, MarkerCreateRequest, MarkerRemoveRequest, MarkerResponse
from app.services.markers import MarkerService

router = APIRouter(prefix="/projects/{project_id}", tags=["markers"])


@router.post("/markers", response_model=APIEnvelope[MarkerResponse])
async def add_marker(project_id: UUID, payload: MarkerCreateRequest, auth: AuthDep, session: SessionDep):
    service = MarkerService(session)
    marker = await service.add_manual_marker(
        project_id=project_id,
        owner_id=auth.user_id,
        page_id=payload.page_id,
        symbol_id=payload.symbol_id,
        bbox=payload.bbox,
    )
    return APIEnvelope(data=marker_to_response(marker))


@router.post("/markers/remove", response_model=APIEnvelope[MarkerResponse])
async def remove_marker(project_id: UUID, payload: MarkerRemoveRequest, auth: AuthDep, session: SessionDep):
    service = MarkerService(session)
    marker = await service.add_manual_remove(
        project_id=project_id,
        owner_id=auth.user_id,
        page_id=payload.page_id,
        symbol_id=payload.symbol_id,
        bbox=payload.bbox,
    )
    return APIEnvelope(data=marker_to_response(marker))
