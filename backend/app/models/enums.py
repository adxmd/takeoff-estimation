from enum import StrEnum


class ProjectStatus(StrEnum):
    DRAFT = "draft"
    READY = "ready"
    ERROR = "error"


class SymbolSource(StrEnum):
    PRESET = "preset"
    CUSTOM = "custom"


class JobType(StrEnum):
    INGEST = "ingest"
    DETECT = "detect"


class JobStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELED = "canceled"


class DetectionSource(StrEnum):
    AI = "ai"
    MANUAL_ADD = "manual_add"
    MANUAL_REMOVE = "manual_remove"
