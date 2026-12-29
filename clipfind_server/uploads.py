"""Streaming and multipart upload, queueing, and job cancellation."""

import re
import uuid
from pathlib import Path
from threading import Event

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile

from .asr import clean_failed_job, transcribe
from .config import (
    ACTIVE,
    LANGUAGES,
    MIB,
    TERMINAL,
    WORKSPACE_RESERVE,
    limit,
    video_types,
)
from .state import Cancelled, check_cancel, get, jobs, lock, public_job, require_disk

router = APIRouter()


async def save_file(request, f, path, cap):
    size = 0
    try:
        with path.open("xb") as out:
            while chunk := await f.read(1024 * 1024):
                size += len(chunk)
                if size > cap:
                    raise HTTPException(413, "Файл слишком большой.")
                if await request.is_disconnected():
                    raise HTTPException(400, "Загрузка прервана.")
                out.write(chunk)
        if not size:
            raise HTTPException(400, "Файл пустой.")
    except BaseException:
        path.unlink(missing_ok=True)
        raise
    finally:
        await f.close()


def allocate_job(request, name, language, key=None, raw=False):
    name = Path(name or "").name
    ext = Path(name).suffix.lower()
    if ext not in video_types:
        raise HTTPException(415, "Выбери MP4, MOV или WebM.")
    if language not in LANGUAGES:
        raise HTTPException(400, "Неизвестный язык.")
    if language == "kk-ru":
        from local_fastconformer import available

        if not available():
            raise HTTPException(503, "FastConformer не установлен.")
    if key is None:
        key = uuid.uuid4().hex
    if not re.fullmatch("[0-9a-f]{32}", key):
        raise HTTPException(400, "Некорректный номер загрузки.")
    directory = request.app.state.storage / key
    with lock:
        ephemeral = [
            j
            for j in jobs.values()
            if not j.get("saved") and j["status"] not in TERMINAL
        ]
        busy = any(j["status"] in ACTIVE for j in ephemeral)
        if (
            key in jobs
            or len(ephemeral) >= 2
            or any(j["status"] == "uploading" for j in ephemeral)
            or (busy and not raw)
        ):
            raise HTTPException(
                409, "Загрузка занята. Дождись завершения или освободи место в очереди."
            )
        terminal = [
            j
            for j in jobs.values()
            if j["status"] in TERMINAL and not j["directory"].exists()
        ]
        for stale in terminal[:-12]:
            jobs.pop(stale["id"], None)
        directory.mkdir()
        job = jobs[key] = dict(
            id=key,
            path=directory / ("video" + ext),
            directory=directory,
            status="uploading",
            progress=0,
            message="Загрузка видео.",
            segments=[],
            face_times=[],
            face_status="idle",
            face_message="",
            filename=name,
            language=language,
            saved=False,
            _cancel=Event(),
        )
        return job


def queue_job(request, job):
    with lock:
        check_cancel(job)
        job.update(status="queued", message="В очереди на обработку.")
        request.app.state.pool.submit(transcribe, job)
    return {"id": job["id"]}


def abandon_upload(job):
    clean_failed_job(job)
    with lock:
        jobs.pop(job["id"], None)


@router.post("/api/uploads", status_code=202)
async def raw_upload(
    request: Request,
    filename: str,
    language: str = "auto",
    upload_id: str | None = None,
):
    from starlette.concurrency import run_in_threadpool
    from starlette.requests import ClientDisconnect

    if (
        request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
        != "application/octet-stream"
    ):
        raise HTTPException(415, "Передай исходный видеофайл.")
    size = request.headers.get("x-file-size", "")
    if not re.fullmatch("[0-9]{1,15}", size):
        raise HTTPException(400, "Укажи размер видео.")
    size = int(size)
    if not size:
        raise HTTPException(400, "Файл пуст.")
    if size > limit:
        raise HTTPException(413, f"Файл слишком большой. Лимит: {limit / MIB:g} МиБ.")
    if (
        request.headers.get("content-length")
        and int(request.headers["content-length"]) != size
    ):
        raise HTTPException(400, "Размер видео не совпадает с запросом.")
    require_disk(request.app.state.storage, size + WORKSPACE_RESERVE)
    job = allocate_job(request, filename, language, upload_id, raw=True)
    received = 0
    next_check = 0
    try:
        with job["path"].open("xb") as f:
            async for chunk in request.stream():
                check_cancel(job)
                if received + len(chunk) > size:
                    raise HTTPException(413, "Размер видео превысил заявленный.")
                if received >= next_check:
                    require_disk(
                        request.app.state.storage, size - received + WORKSPACE_RESERVE
                    )
                    next_check = received + 32 * MIB
                if chunk:
                    await run_in_threadpool(f.write, chunk)
                    received += len(chunk)
        if received != size:
            raise HTTPException(400, "Видео загрузилось не полностью.")
        if await request.is_disconnected():
            raise Cancelled
        return queue_job(request, job)
    except (Cancelled, ClientDisconnect):
        abandon_upload(job)
        raise HTTPException(409, "Загрузка отменена.")
    except OSError as exc:
        abandon_upload(job)
        raise HTTPException(
            507, "Не удалось записать видео: проверь свободное место."
        ) from exc
    except BaseException:
        abandon_upload(job)
        raise


@router.post("/api/jobs", status_code=202)
async def new(
    request: Request, video: UploadFile = File(...), language: str = Form("auto")
):
    require_disk(request.app.state.storage, (video.size or 0) + WORKSPACE_RESERVE)
    job = allocate_job(request, video.filename, language)
    try:
        await save_file(request, video, job["path"], limit)
        return queue_job(request, job)
    except BaseException:
        abandon_upload(job)
        raise


@router.post("/api/jobs/{id}/cancel", status_code=202)
def cancel_processing(id: str):
    with lock:
        job = get(id)
        if job["status"] == "cancelled":
            return public_job(job)
        if job.get("saved") or job["status"] not in ACTIVE:
            raise HTTPException(409, "Обработка уже закончилась.")
        job["_cancel"].set()
        job.update(status="cancelling", message="Останавливаю обработку.")
        return public_job(job)
