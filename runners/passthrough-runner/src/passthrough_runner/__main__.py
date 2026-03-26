"""
Entry point for the manta-runner console script.

Environment variables injected by the queue-manager:
  MANTA_JOB_ID       — job ID (used as run_id)
  MANTA_CALLBACK_URL — queue-manager endpoint to POST RunResult
  MANTA_ASSET_ID     — SUT asset_id for storage-service download
  MANTA_STORAGE_URL  — storage-service base URL (default: http://storage-service:8004)
"""

from __future__ import annotations

import asyncio
import os
import stat
from pathlib import Path
from uuid import UUID

import httpx
from manta_sdk import RunContext

from .runner import PassthroughRunner


async def _main() -> None:
    job_id = os.environ["MANTA_JOB_ID"]
    callback_url = os.environ["MANTA_CALLBACK_URL"]
    asset_id = os.environ["MANTA_ASSET_ID"]
    storage_url = os.environ.get("MANTA_STORAGE_URL", "http://storage-service:8004")

    sut_path = Path("/tmp/manta-sut/binary")  # noqa: S108
    sut_path.parent.mkdir(parents=True, exist_ok=True)

    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.get(f"{storage_url}/assets/{asset_id}/download")
        resp.raise_for_status()
        sut_path.write_bytes(resp.content)

    sut_path.chmod(sut_path.stat().st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)

    ctx = RunContext(
        run_id=UUID(job_id),
        team_id="manta",
        test_files=[],
        env={"SUT_PATH": str(sut_path)},
    )

    runner = PassthroughRunner()
    result = await runner.run(ctx)

    payload = {
        "status": result.status.value,
        "total_cases": result.total_tests,
        "passed": result.passed,
        "failed": result.failed,
        "error": result.errors,
        "duration_seconds": result.duration_ms / 1000,
        "test_cases": [
            {
                "name": tc.name,
                "status": tc.status.value,
                "duration_seconds": tc.duration_ms / 1000,
                "error_message": tc.error_message,
                "stdout": tc.stdout or None,
            }
            for tc in result.test_cases
        ],
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        await client.post(callback_url, json=payload)


def run() -> None:
    asyncio.run(_main())


if __name__ == "__main__":
    run()
