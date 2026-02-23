from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.errors import register_error_handlers
from app.core.logging import configure_logging
from app.jobs.handlers import process_job, recover_jobs
from app.jobs.queue import job_queue


@asynccontextmanager
async def lifespan(_: FastAPI):
    await job_queue.start(process_job)

    queued_job_ids = await recover_jobs()
    for job_id in queued_job_ids:
        await job_queue.enqueue(job_id)

    yield

    await job_queue.stop()


configure_logging()
app = FastAPI(title=settings.app_name, lifespan=lifespan)

register_error_handlers(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.api_prefix)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
