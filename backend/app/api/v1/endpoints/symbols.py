from uuid import UUID

from fastapi import APIRouter

from app.api.deps import AuthDep, SessionDep, StorageDep
from app.api.v1.serializers import symbol_to_response
from app.models.schemas import (
    APIEnvelope,
    SymbolCustomRequest,
    SymbolPresetRequest,
    SymbolResponse,
    UpdatePriceRequest,
)
from app.services.symbols import SymbolService

router = APIRouter(prefix="/projects/{project_id}/symbols", tags=["symbols"])


@router.get("", response_model=APIEnvelope[list[SymbolResponse]])
async def list_symbols(project_id: UUID, auth: AuthDep, session: SessionDep, storage: StorageDep):
    service = SymbolService(session=session, storage=storage)
    symbols = await service.list_symbols(project_id=project_id, owner_id=auth.user_id)
    return APIEnvelope(data=[symbol_to_response(symbol) for symbol in symbols])


@router.post("/preset", response_model=APIEnvelope[SymbolResponse])
async def create_preset_symbol(
    project_id: UUID,
    payload: SymbolPresetRequest,
    auth: AuthDep,
    session: SessionDep,
    storage: StorageDep,
):
    service = SymbolService(session=session, storage=storage)
    symbol = await service.create_preset_symbol(
        project_id=project_id,
        owner_id=auth.user_id,
        preset_key=payload.preset_key,
        name=payload.name,
    )
    return APIEnvelope(data=symbol_to_response(symbol))


@router.post("/custom", response_model=APIEnvelope[SymbolResponse])
async def create_custom_symbol(
    project_id: UUID,
    payload: SymbolCustomRequest,
    auth: AuthDep,
    session: SessionDep,
    storage: StorageDep,
):
    service = SymbolService(session=session, storage=storage)
    symbol = await service.create_custom_symbol(
        project_id=project_id,
        owner_id=auth.user_id,
        name=payload.name,
        page_id=payload.page_id,
        bbox=payload.bbox.model_dump(),
    )
    return APIEnvelope(data=symbol_to_response(symbol))


@router.patch("/{symbol_id}/price", response_model=APIEnvelope[SymbolResponse])
async def update_price(
    project_id: UUID,
    symbol_id: UUID,
    payload: UpdatePriceRequest,
    auth: AuthDep,
    session: SessionDep,
    storage: StorageDep,
):
    service = SymbolService(session=session, storage=storage)
    symbol = await service.update_price(
        project_id=project_id,
        symbol_id=symbol_id,
        owner_id=auth.user_id,
        unit_price=payload.unit_price,
    )
    return APIEnvelope(data=symbol_to_response(symbol))
