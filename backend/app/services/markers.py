from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.errors import AppError
from app.cv.geometry import bbox_iou
from app.models.enums import DetectionSource
from app.models.schemas import BBox
from app.repositories.markers import MarkerRepository
from app.repositories.pages import PageRepository
from app.repositories.projects import ProjectRepository
from app.repositories.symbols import SymbolRepository


class MarkerService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.projects = ProjectRepository(session)
        self.pages = PageRepository(session)
        self.symbols = SymbolRepository(session)
        self.markers = MarkerRepository(session)

    async def _validate_scope(self, project_id: UUID, owner_id: str, page_id: UUID, symbol_id: UUID) -> None:
        project = await self.projects.get_owned(project_id=project_id, owner_id=owner_id)
        if project is None:
            raise AppError(status_code=404, code="PROJECT_NOT_FOUND", message="Project not found.")

        page = await self.pages.get_by_id(page_id)
        if page is None or page.project_id != project_id:
            raise AppError(status_code=404, code="PAGE_NOT_FOUND", message="Page not found.")

        symbol = await self.symbols.get_by_id(symbol_id)
        if symbol is None or symbol.project_id != project_id:
            raise AppError(status_code=404, code="SYMBOL_NOT_FOUND", message="Symbol not found.")

    async def add_manual_marker(
        self,
        project_id: UUID,
        owner_id: str,
        page_id: UUID,
        symbol_id: UUID,
        bbox: BBox,
    ):
        await self._validate_scope(
            project_id=project_id,
            owner_id=owner_id,
            page_id=page_id,
            symbol_id=symbol_id,
        )
        marker = await self.markers.create(
            project_id=project_id,
            page_id=page_id,
            symbol_id=symbol_id,
            source=DetectionSource.MANUAL_ADD,
            bbox=bbox.model_dump(),
            created_by=owner_id,
        )
        await self.session.commit()
        await self.session.refresh(marker)
        return marker

    async def add_manual_remove(
        self,
        project_id: UUID,
        owner_id: str,
        page_id: UUID,
        symbol_id: UUID,
        bbox: BBox,
    ):
        await self._validate_scope(
            project_id=project_id,
            owner_id=owner_id,
            page_id=page_id,
            symbol_id=symbol_id,
        )
        marker = await self.markers.create(
            project_id=project_id,
            page_id=page_id,
            symbol_id=symbol_id,
            source=DetectionSource.MANUAL_REMOVE,
            bbox=bbox.model_dump(),
            created_by=owner_id,
        )
        await self.session.commit()
        await self.session.refresh(marker)
        return marker

    async def list_effective_markers(self, project_id: UUID, owner_id: str, page_number: int | None = None):
        project = await self.projects.get_owned(project_id=project_id, owner_id=owner_id)
        if project is None:
            raise AppError(status_code=404, code="PROJECT_NOT_FOUND", message="Project not found.")

        pages = await self.pages.list_by_project(project_id)
        page_ids = {page.id: page.page_number for page in pages}

        active = await self.markers.list_active_by_project(project_id)
        manual_removals = [
            marker
            for marker in active
            if marker.source == DetectionSource.MANUAL_REMOVE
            and (page_number is None or page_ids.get(marker.page_id) == page_number)
        ]
        candidates = [
            marker
            for marker in active
            if marker.source in {DetectionSource.AI, DetectionSource.MANUAL_ADD}
            and (page_number is None or page_ids.get(marker.page_id) == page_number)
        ]

        effective = []
        for candidate in candidates:
            cbox = BBox(**candidate.bbox)
            suppressed = False
            for removal in manual_removals:
                if removal.page_id != candidate.page_id or removal.symbol_id != candidate.symbol_id:
                    continue
                rbox = BBox(**removal.bbox)
                if bbox_iou(cbox, rbox) >= settings.manual_remove_iou:
                    suppressed = True
                    break
            if not suppressed:
                effective.append(candidate)

        return effective
