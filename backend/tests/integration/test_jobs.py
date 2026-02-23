import asyncio
from uuid import uuid4

import pytest

from app.jobs.queue import JobQueue


@pytest.mark.asyncio
async def test_queue_executes_job_handler() -> None:
    queue = JobQueue()
    seen: list[str] = []

    async def handler(job_id):
        seen.append(str(job_id))

    await queue.start(handler)
    job_id = uuid4()
    await queue.enqueue(job_id)

    await asyncio.sleep(0.05)
    await queue.stop()

    assert seen == [str(job_id)]
