from decimal import Decimal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.db import Symbol
from app.models.enums import SymbolSource


class SymbolRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self,
        project_id: UUID,
        name: str,
        source: SymbolSource,
        template_path: str,
        template_page_id: UUID | None,
        template_bbox: dict[str, int] | None,
    ) -> Symbol:
        symbol = Symbol(
            project_id=project_id,
            name=name,
            source=source,
            template_path=template_path,
            template_page_id=template_page_id,
            template_bbox=template_bbox,
        )
        self.session.add(symbol)
        await self.session.flush()
        return symbol

    async def list_by_project(self, project_id: UUID) -> list[Symbol]:
        result = await self.session.execute(
            select(Symbol)
            .where(Symbol.project_id == project_id, Symbol.is_active.is_(True))
            .order_by(Symbol.created_at.asc())
        )
        return list(result.scalars().all())

    async def list_all_by_project(self, project_id: UUID) -> list[Symbol]:
        result = await self.session.execute(
            select(Symbol).where(Symbol.project_id == project_id).order_by(Symbol.created_at.asc())
        )
        return list(result.scalars().all())

    async def get_by_id(self, symbol_id: UUID) -> Symbol | None:
        result = await self.session.execute(select(Symbol).where(Symbol.id == symbol_id))
        return result.scalar_one_or_none()

    async def get_by_ids(self, project_id: UUID, symbol_ids: list[UUID]) -> list[Symbol]:
        result = await self.session.execute(
            select(Symbol).where(
                Symbol.project_id == project_id,
                Symbol.id.in_(symbol_ids),
                Symbol.is_active.is_(True),
            )
        )
        return list(result.scalars().all())

    async def update_unit_price(self, symbol: Symbol, unit_price: Decimal) -> Symbol:
        symbol.unit_price = unit_price
        await self.session.flush()
        return symbol
