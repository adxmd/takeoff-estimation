from uuid import UUID

import cv2
import numpy as np
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.errors import AppError
from app.cv.matching import multi_scale_template_match
from app.models.db import Job
from app.models.enums import JobType
from app.models.schemas import DetectRequest
from app.repositories.jobs import JobRepository
from app.repositories.markers import MarkerRepository
from app.repositories.pages import PageRepository
from app.repositories.projects import ProjectRepository
from app.repositories.symbols import SymbolRepository
from app.services.storage import StorageService


class DetectionService:
    def __init__(self, session: AsyncSession, storage: StorageService) -> None:
        self.session = session
        self.storage = storage
        self.projects = ProjectRepository(session)
        self.pages = PageRepository(session)
        self.symbols = SymbolRepository(session)
        self.jobs = JobRepository(session)
        self.markers = MarkerRepository(session)

    async def queue_detect_job(self, project_id: UUID, owner_id: str, payload: DetectRequest) -> Job:
        project = await self.projects.get_owned(project_id=project_id, owner_id=owner_id)
        if project is None:
            raise AppError(status_code=404, code="PROJECT_NOT_FOUND", message="Project not found.")

        symbols = await self.symbols.get_by_ids(project_id=project_id, symbol_ids=payload.symbol_ids)
        if len(symbols) != len(payload.symbol_ids):
            raise AppError(status_code=400, code="SYMBOL_SCOPE_INVALID", message="Invalid symbol selection.")

        params: dict[str, object] = {
            "symbol_ids": [str(symbol_id) for symbol_id in payload.symbol_ids],
            "page_numbers": payload.page_numbers,
            "threshold": payload.threshold,
            "scale_min": payload.scale_min,
            "scale_max": payload.scale_max,
            "num_scales": payload.num_scales,
            "nms_iou": payload.nms_iou,
        }

        job = await self.jobs.create(
            project_id=project_id,
            job_type=JobType.DETECT,
            params=params,
            created_by=owner_id,
        )
        await self.session.commit()
        await self.session.refresh(job)
        return job

    @staticmethod
    def _decode_grayscale_image(data: bytes) -> np.ndarray:
        arr = np.frombuffer(data, dtype=np.uint8)
        decoded = cv2.imdecode(arr, cv2.IMREAD_GRAYSCALE)
        if decoded is None:
            raise AppError(status_code=500, code="IMAGE_DECODE_FAILED", message="Failed to decode image.")
        return decoded

    async def execute_detect_job(self, job: Job) -> None:
        project = await self.projects.get_owned(project_id=job.project_id, owner_id=job.created_by)
        if project is None:
            raise AppError(status_code=404, code="PROJECT_NOT_FOUND", message="Project not found.")

        params = job.params
        raw_symbol_ids = params.get("symbol_ids")
        page_numbers = params.get("page_numbers")
        if not isinstance(raw_symbol_ids, list) or not all(isinstance(sid, str) for sid in raw_symbol_ids):
            raise AppError(status_code=400, code="INVALID_JOB_PARAMS", message="Invalid detect symbol_ids.")

        symbol_ids = [UUID(sid) for sid in raw_symbol_ids]

        threshold = float(params.get("threshold", settings.default_threshold))
        scale_min = float(params.get("scale_min", settings.default_scale_min))
        scale_max = float(params.get("scale_max", settings.default_scale_max))
        num_scales = int(params.get("num_scales", settings.default_num_scales))
        nms_iou = float(params.get("nms_iou", settings.default_nms_iou))

        symbols = await self.symbols.get_by_ids(project_id=project.id, symbol_ids=symbol_ids)
        if len(symbols) != len(symbol_ids):
            raise AppError(status_code=400, code="SYMBOL_SCOPE_INVALID", message="Invalid symbol scope in job.")

        selected_pages = (
            await self.pages.list_by_project(project.id)
            if page_numbers is None
            else await self.pages.get_by_page_numbers(project.id, [int(num) for num in page_numbers])
        )
        if not selected_pages:
            raise AppError(status_code=400, code="NO_PAGES_SELECTED", message="No pages available to process.")

        total_units = len(selected_pages) * len(symbols)
        await self.jobs.mark_running(job=job, progress_total=total_units)
        await self.session.commit()

        page_ids = [page.id for page in selected_pages]
        await self.markers.deactivate_ai_for_scope(project.id, page_ids=page_ids, symbol_ids=symbol_ids)
        await self.session.commit()

        progress = 0
        for page in selected_pages:
            page_img_data = await self.storage.download_bytes(page.full_image_path)
            page_img = self._decode_grayscale_image(page_img_data)

            for symbol in symbols:
                template_data = await self.storage.download_bytes(symbol.template_path)
                template_img = self._decode_grayscale_image(template_data)

                detections = multi_scale_template_match(
                    image=page_img,
                    template=template_img,
                    threshold=threshold,
                    scale_min=scale_min,
                    scale_max=scale_max,
                    num_scales=num_scales,
                    nms_iou=nms_iou,
                )

                await self.markers.bulk_create_ai(
                    project_id=project.id,
                    page_id=page.id,
                    symbol_id=symbol.id,
                    detections=[detection.to_dict() for detection in detections],
                    run_id=job.id,
                    created_by=job.created_by,
                )

                progress += 1
                await self.jobs.mark_progress(job=job, progress_current=progress, progress_total=total_units)
                await self.session.commit()

        await self.jobs.mark_succeeded(job)
        await self.session.commit()
