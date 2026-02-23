import io
from uuid import UUID, uuid4

import cv2
import numpy as np
from PIL import Image, ImageDraw
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError
from app.models.enums import SymbolSource
from app.repositories.pages import PageRepository
from app.repositories.projects import ProjectRepository
from app.repositories.symbols import SymbolRepository
from app.services.storage import StorageService


class SymbolService:
    def __init__(self, session: AsyncSession, storage: StorageService) -> None:
        self.session = session
        self.storage = storage
        self.projects = ProjectRepository(session)
        self.pages = PageRepository(session)
        self.symbols = SymbolRepository(session)

    async def _get_project(self, project_id: UUID, owner_id: str):
        project = await self.projects.get_owned(project_id=project_id, owner_id=owner_id)
        if project is None:
            raise AppError(status_code=404, code="PROJECT_NOT_FOUND", message="Project not found.")
        return project

    @staticmethod
    def _preset_image_bytes(preset_key: str) -> bytes:
        image = Image.new("L", (64, 64), color=255)
        draw = ImageDraw.Draw(image)

        if preset_key == "duplex_outlet":
            draw.rectangle((10, 8, 54, 56), outline=0, width=2)
            draw.ellipse((20, 20, 28, 28), outline=0, width=2)
            draw.ellipse((36, 20, 44, 28), outline=0, width=2)
            draw.arc((20, 34, 44, 52), start=200, end=340, fill=0, width=2)
        elif preset_key == "single_pole_switch":
            draw.rectangle((12, 8, 52, 56), outline=0, width=2)
            draw.polygon([(32, 18), (45, 40), (19, 40)], outline=0, fill=255)
            draw.line((32, 18, 32, 48), fill=0, width=2)
        else:
            raise AppError(
                status_code=400,
                code="INVALID_PRESET",
                message="Unknown preset key.",
                details={"preset_key": preset_key},
            )

        buff = io.BytesIO()
        image.save(buff, format="PNG")
        return buff.getvalue()

    async def create_preset_symbol(self, project_id: UUID, owner_id: str, preset_key: str, name: str):
        await self._get_project(project_id=project_id, owner_id=owner_id)

        image_bytes = self._preset_image_bytes(preset_key=preset_key)
        template_path = f"{owner_id}/templates/{project_id}/{uuid4()}.png"
        await self.storage.upload_bytes(template_path, image_bytes, content_type="image/png")

        symbol = await self.symbols.create(
            project_id=project_id,
            name=name,
            source=SymbolSource.PRESET,
            template_path=template_path,
            template_page_id=None,
            template_bbox=None,
        )
        await self.session.commit()
        await self.session.refresh(symbol)
        return symbol

    async def create_custom_symbol(
        self,
        project_id: UUID,
        owner_id: str,
        name: str,
        page_id: UUID,
        bbox: dict[str, int],
    ):
        await self._get_project(project_id=project_id, owner_id=owner_id)

        page = await self.pages.get_by_id(page_id)
        if page is None or page.project_id != project_id:
            raise AppError(status_code=404, code="PAGE_NOT_FOUND", message="Page not found in project.")

        page_bytes = await self.storage.download_bytes(page.full_image_path)
        image_arr = np.frombuffer(page_bytes, dtype=np.uint8)
        image = cv2.imdecode(image_arr, cv2.IMREAD_GRAYSCALE)
        if image is None:
            raise AppError(status_code=500, code="IMAGE_DECODE_FAILED", message="Failed to decode page image.")

        x, y, w, h = bbox["x"], bbox["y"], bbox["w"], bbox["h"]
        if x < 0 or y < 0 or x + w > image.shape[1] or y + h > image.shape[0]:
            raise AppError(status_code=400, code="INVALID_BBOX", message="Custom symbol bbox is out of bounds.")

        cropped = image[y : y + h, x : x + w]
        encoded, png_bytes = cv2.imencode(".png", cropped)
        if not encoded:
            raise AppError(status_code=500, code="CROP_ENCODE_FAILED", message="Failed to encode symbol crop.")

        template_path = f"{owner_id}/templates/{project_id}/{uuid4()}.png"
        await self.storage.upload_bytes(template_path, png_bytes.tobytes(), content_type="image/png")

        symbol = await self.symbols.create(
            project_id=project_id,
            name=name,
            source=SymbolSource.CUSTOM,
            template_path=template_path,
            template_page_id=page_id,
            template_bbox=bbox,
        )
        await self.session.commit()
        await self.session.refresh(symbol)
        return symbol

    async def list_symbols(self, project_id: UUID, owner_id: str):
        await self._get_project(project_id=project_id, owner_id=owner_id)
        return await self.symbols.list_by_project(project_id)

    async def update_price(self, project_id: UUID, symbol_id: UUID, owner_id: str, unit_price):
        await self._get_project(project_id=project_id, owner_id=owner_id)
        symbol = await self.symbols.get_by_id(symbol_id)
        if symbol is None or symbol.project_id != project_id:
            raise AppError(status_code=404, code="SYMBOL_NOT_FOUND", message="Symbol not found.")

        updated = await self.symbols.update_unit_price(symbol=symbol, unit_price=unit_price)
        await self.session.commit()
        await self.session.refresh(updated)
        return updated
