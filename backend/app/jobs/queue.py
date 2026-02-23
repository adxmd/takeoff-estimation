import asyncio
import logging
from collections.abc import Awaitable, Callable
from uuid import UUID

from app.core.errors import AppError


class JobQueue:
    def __init__(self) -> None:
        self._queue: asyncio.Queue[UUID] = asyncio.Queue()
        self._worker_task: asyncio.Task[None] | None = None
        self._handler: Callable[[UUID], Awaitable[None]] | None = None
        self._stop_event = asyncio.Event()
        self._logger = logging.getLogger(__name__)

    async def start(self, handler: Callable[[UUID], Awaitable[None]]) -> None:
        if self._worker_task is not None:
            return
        self._handler = handler
        self._stop_event.clear()
        self._worker_task = asyncio.create_task(self._worker(), name="takeoff-job-worker")
        self._logger.info("job_queue_started")

    async def stop(self) -> None:
        self._stop_event.set()
        if self._worker_task is None:
            return

        self._worker_task.cancel()
        try:
            await self._worker_task
        except asyncio.CancelledError:
            pass
        finally:
            self._worker_task = None
            self._logger.info("job_queue_stopped")

    async def enqueue(self, job_id: UUID) -> None:
        if self._worker_task is None:
            raise AppError(status_code=503, code="QUEUE_NOT_READY", message="Job queue is not started.")
        await self._queue.put(job_id)

    async def _worker(self) -> None:
        while not self._stop_event.is_set():
            job_id = await self._queue.get()
            try:
                if self._handler is None:
                    raise RuntimeError("Job handler is not configured")
                await self._handler(job_id)
            except Exception:  # noqa: BLE001
                self._logger.exception("job_execution_failed", extra={"job_id": str(job_id)})
            finally:
                self._queue.task_done()


job_queue = JobQueue()
