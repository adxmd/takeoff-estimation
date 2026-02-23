from datetime import datetime
from decimal import Decimal
from typing import Any, Generic, TypeVar
from uuid import UUID

from pydantic import BaseModel, Field, field_validator, model_validator

from app.models.enums import DetectionSource, JobStatus, JobType, ProjectStatus, SymbolSource


T = TypeVar("T")


class APIEnvelope(BaseModel, Generic[T]):
    data: T


class BBox(BaseModel):
    x1: int
    y1: int
    x2: int
    y2: int

    @field_validator("x2")
    @classmethod
    def validate_x2(cls, value: int, info: Any) -> int:
        x1 = info.data.get("x1")
        if x1 is not None and value <= x1:
            raise ValueError("x2 must be greater than x1")
        return value

    @field_validator("y2")
    @classmethod
    def validate_y2(cls, value: int, info: Any) -> int:
        y1 = info.data.get("y1")
        if y1 is not None and value <= y1:
            raise ValueError("y2 must be greater than y1")
        return value


class CropBBox(BaseModel):
    x: int
    y: int
    w: int
    h: int

    @model_validator(mode="after")
    def validate_size(self) -> "CropBBox":
        if self.w <= 0 or self.h <= 0:
            raise ValueError("w and h must be greater than zero")
        return self


class ProjectCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    pdf_path: str = Field(min_length=1)


class ProjectResponse(BaseModel):
    id: UUID
    owner_id: str
    name: str
    pdf_path: str
    page_count: int
    status: ProjectStatus
    created_at: datetime
    updated_at: datetime


class ProjectDeleteResponse(BaseModel):
    project_id: UUID
    deleted: bool = True


class ProjectPageResponse(BaseModel):
    id: UUID
    project_id: UUID
    page_number: int
    full_image_path: str
    display_image_path: str
    width: int
    height: int
    created_at: datetime


class IngestRequest(BaseModel):
    pdf_path: str = Field(min_length=1)
    dpi: int = Field(default=300, ge=100, le=600)


class SymbolPresetRequest(BaseModel):
    preset_key: str
    name: str = Field(min_length=1, max_length=80)


class SymbolCustomRequest(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    page_id: UUID
    bbox: CropBBox


class SymbolResponse(BaseModel):
    id: UUID
    project_id: UUID
    name: str
    source: SymbolSource
    template_path: str
    template_page_id: UUID | None
    template_bbox: dict[str, int] | None
    unit_price: Decimal
    is_active: bool
    created_at: datetime


class DetectRequest(BaseModel):
    symbol_ids: list[UUID] = Field(min_length=1)
    page_numbers: list[int] | None = None
    threshold: float = Field(default=0.8, ge=0.5, le=0.99)
    scale_min: float = Field(default=0.8, ge=0.5, le=1.5)
    scale_max: float = Field(default=1.2, ge=0.5, le=2.0)
    num_scales: int = Field(default=9, ge=3, le=21)
    nms_iou: float = Field(default=0.3, ge=0.01, le=0.95)

    @model_validator(mode="after")
    def validate_scale_range(self) -> "DetectRequest":
        if self.scale_min > self.scale_max:
            raise ValueError("scale_min must be <= scale_max")
        return self


class JobResponse(BaseModel):
    id: UUID
    project_id: UUID
    type: JobType
    status: JobStatus
    params: dict[str, Any]
    progress_current: int
    progress_total: int
    error_message: str | None
    created_by: str
    created_at: datetime
    updated_at: datetime


class MarkerCreateRequest(BaseModel):
    page_id: UUID
    symbol_id: UUID
    action: str = Field(default="add")
    bbox: BBox


class MarkerRemoveRequest(BaseModel):
    page_id: UUID
    symbol_id: UUID
    bbox: BBox


class MarkerResponse(BaseModel):
    id: UUID
    project_id: UUID
    page_id: UUID
    symbol_id: UUID
    source: DetectionSource
    bbox: BBox
    confidence: float | None
    run_id: UUID | None
    is_active: bool
    created_by: str
    created_at: datetime


class UpdatePriceRequest(BaseModel):
    unit_price: Decimal = Field(ge=0)


class EffectiveMarkerResponse(BaseModel):
    page_id: UUID
    symbol_id: UUID
    marker_id: UUID
    source: DetectionSource
    bbox: BBox
    confidence: float | None
