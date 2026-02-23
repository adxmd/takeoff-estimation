from uuid import UUID

from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.db import Marker
from app.models.enums import DetectionSource


class MarkerRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def deactivate_ai_for_scope(
        self,
        project_id: UUID,
        page_ids: list[UUID],
        symbol_ids: list[UUID],
    ) -> None:
        await self.session.execute(
            update(Marker)
            .where(
                Marker.project_id == project_id,
                Marker.page_id.in_(page_ids),
                Marker.symbol_id.in_(symbol_ids),
                Marker.source == DetectionSource.AI,
                Marker.is_active.is_(True),
            )
            .values(is_active=False)
        )

    async def create(
        self,
        project_id: UUID,
        page_id: UUID,
        symbol_id: UUID,
        source: DetectionSource,
        bbox: dict[str, int],
        created_by: str,
        confidence: float | None = None,
        run_id: UUID | None = None,
    ) -> Marker:
        marker = Marker(
            project_id=project_id,
            page_id=page_id,
            symbol_id=symbol_id,
            source=source,
            bbox=bbox,
            confidence=confidence,
            run_id=run_id,
            created_by=created_by,
        )
        self.session.add(marker)
        await self.session.flush()
        return marker

    async def bulk_create_ai(
        self,
        project_id: UUID,
        page_id: UUID,
        symbol_id: UUID,
        detections: list[dict[str, int | float]],
        run_id: UUID,
        created_by: str,
    ) -> list[Marker]:
        created: list[Marker] = []
        for detection in detections:
            marker = Marker(
                project_id=project_id,
                page_id=page_id,
                symbol_id=symbol_id,
                source=DetectionSource.AI,
                bbox={
                    "x1": int(detection["x1"]),
                    "y1": int(detection["y1"]),
                    "x2": int(detection["x2"]),
                    "y2": int(detection["y2"]),
                },
                confidence=float(detection["confidence"]),
                run_id=run_id,
                created_by=created_by,
                is_active=True,
            )
            self.session.add(marker)
            created.append(marker)
        await self.session.flush()
        return created

    async def list_active_by_project(self, project_id: UUID) -> list[Marker]:
        result = await self.session.execute(
            select(Marker)
            .where(Marker.project_id == project_id, Marker.is_active.is_(True))
            .order_by(Marker.created_at.asc())
        )
        return list(result.scalars().all())
