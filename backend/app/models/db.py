from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    Uuid,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.models.enums import DetectionSource, JobStatus, JobType, ProjectStatus, SymbolSource


class Base(DeclarativeBase):
    pass


def enum_value_list(enum_cls: type[ProjectStatus] | type[SymbolSource] | type[JobType] | type[JobStatus] | type[DetectionSource]) -> list[str]:
    return [item.value for item in enum_cls]


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    owner_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    pdf_path: Mapped[str] = mapped_column(Text, nullable=False)
    page_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    status: Mapped[ProjectStatus] = mapped_column(
        Enum(ProjectStatus, name="project_status", values_callable=enum_value_list),
        nullable=False,
        default=ProjectStatus.DRAFT,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )


class ProjectPage(Base):
    __tablename__ = "project_pages"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("projects.id", ondelete="CASCADE"))
    page_number: Mapped[int] = mapped_column(Integer, nullable=False)
    full_image_path: Mapped[str] = mapped_column(Text, nullable=False)
    display_image_path: Mapped[str] = mapped_column(Text, nullable=False)
    width: Mapped[int] = mapped_column(Integer, nullable=False)
    height: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    __table_args__ = (Index("ix_project_pages_project_page", "project_id", "page_number", unique=True),)


class Symbol(Base):
    __tablename__ = "symbols"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("projects.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    source: Mapped[SymbolSource] = mapped_column(
        Enum(SymbolSource, name="symbol_source", values_callable=enum_value_list),
        nullable=False,
    )
    template_path: Mapped[str] = mapped_column(Text, nullable=False)
    template_page_id: Mapped[UUID | None] = mapped_column(Uuid, ForeignKey("project_pages.id"), nullable=True)
    template_bbox: Mapped[dict[str, int] | None] = mapped_column(JSON, nullable=True)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=Decimal("0"))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("projects.id", ondelete="CASCADE"))
    type: Mapped[JobType] = mapped_column(
        Enum(JobType, name="job_type", values_callable=enum_value_list),
        nullable=False,
    )
    status: Mapped[JobStatus] = mapped_column(
        Enum(JobStatus, name="job_status", values_callable=enum_value_list),
        nullable=False,
    )
    params: Mapped[dict[str, object]] = mapped_column(JSON, nullable=False)
    progress_current: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    progress_total: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_by: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )


class Marker(Base):
    __tablename__ = "markers"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("projects.id", ondelete="CASCADE"))
    page_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("project_pages.id", ondelete="CASCADE"))
    symbol_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("symbols.id", ondelete="CASCADE"))
    source: Mapped[DetectionSource] = mapped_column(
        Enum(DetectionSource, name="detection_source", values_callable=enum_value_list),
        nullable=False,
    )
    bbox: Mapped[dict[str, int]] = mapped_column(JSON, nullable=False)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    run_id: Mapped[UUID | None] = mapped_column(Uuid, ForeignKey("jobs.id"), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_by: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    __table_args__ = (
        Index(
            "ix_markers_lookup",
            "project_id",
            "symbol_id",
            "page_id",
            "source",
            "is_active",
        ),
    )
