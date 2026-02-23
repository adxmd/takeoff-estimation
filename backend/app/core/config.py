from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Takeoff Tool API"
    environment: str = "development"
    api_prefix: str = "/api/v1"

    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/takeoff"

    supabase_url: str = ""
    supabase_anon_key: str = ""
    supabase_service_role_key: str = ""
    supabase_jwt_secret: str = ""
    supabase_bucket: str = "blueprints"
    signed_url_ttl_seconds: int = 300

    runtime_dir: str = "runtime"

    max_pages_per_project: int = 25

    default_threshold: float = 0.8
    default_scale_min: float = 0.8
    default_scale_max: float = 1.2
    default_num_scales: int = 9
    default_nms_iou: float = 0.3
    manual_remove_iou: float = 0.5

    detect_job_timeout_seconds: int = 600
    ingest_job_timeout_seconds: int = 600

    seed_preset_outlet: str = "duplex_outlet"
    seed_preset_switch: str = "single_pole_switch"

    log_level: str = "INFO"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
