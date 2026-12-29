"""Shared job state, disk checks, and cancellation helpers."""

import logging
import shutil
from threading import RLock

from fastapi import HTTPException

jobs = {}
lock = RLock()
log = logging.getLogger("uvicorn.error")


class Cancelled(Exception):
    pass


def get(id):
    with lock:
        if id not in jobs:
            raise HTTPException(404, "Видео не найдено или сеанс завершён.")
        return jobs[id]


def set_job(job, **fields):
    with lock:
        job.update(fields)


def disk_ok(path, required):
    try:
        return shutil.disk_usage(path).free >= required
    except OSError:
        return False


def require_disk(path, required):
    if not disk_ok(path, required):
        raise HTTPException(
            507, "Недостаточно места на диске для видео, звука и клипов."
        )


def check_cancel(job):
    signal = job.get("_cancel")
    if signal is not None and signal.is_set():
        raise Cancelled


def progress_step(job, p):
    check_cancel(job)
    set_job(job, progress=p)


def ready_job(job, **data):
    with lock:
        check_cancel(job)
        job.update(status="ready", progress=100, **data)


def public_job(job):
    return {
        k: v
        for k, v in job.items()
        if k not in {"path", "directory", "_transient_directory"}
        and not k.startswith("_")
    }
