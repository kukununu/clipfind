"""Video playback, clip export, and on-demand face matching."""

import os
import shutil
import subprocess
import uuid
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse

from .config import ACTIVE, DISK_MARGIN, EXPORT_BUDGET, face_models, video_types
from .state import get, jobs, lock, log, require_disk, set_job
from .uploads import save_file

router = APIRouter()


def run(args, timeout):
    return subprocess.run(
        args,
        capture_output=True,
        check=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
    ).stdout.strip()


@router.get("/api/jobs/{id}/video")
def video(id: str):
    path = get(id)["path"]
    if not path.is_file():
        raise HTTPException(404, "Видео недоступно.")
    return FileResponse(path, media_type=video_types[path.suffix])


def face_ready():
    return any(face_models.glob("*yunet*.onnx")) and any(
        face_models.glob("*sface*.onnx")
    )


def match(job, ref):
    try:
        from face_scan import scan

        set_job(job, face_status="processing", face_message="Ищу лицо в кадрах…")
        times = scan(
            job["path"], ref, progress=lambda p: set_job(job, face_progress=int(p))
        )
        set_job(
            job,
            face_times=times,
            face_status="ready",
            face_progress=100,
            face_message=f"Совпадений в выбранных кадрах: {len(times)}",
        )
    except Exception as e:
        log.exception("Face processing failed")
        set_job(
            job,
            face_status="error",
            face_times=[],
            face_message=str(e)
            if isinstance(e, (ValueError, RuntimeError))
            else "Не удалось обработать фото.",
        )
    finally:
        ref.unlink(missing_ok=True)


@router.post("/api/jobs/{id}/face", status_code=202)
async def attach_face(request: Request, id: str, image: UploadFile = File(...)):
    job = get(id)
    if not face_ready():
        raise HTTPException(503, "Модели YuNet и SFace не готовы.")
    ext = Path(image.filename or "").suffix.lower()
    if ext not in {".jpg", ".jpeg", ".png", ".webp"}:
        raise HTTPException(415, "Добавь фото JPG, PNG или WebP.")
    with lock:
        if (
            job["status"] != "ready"
            or job["face_status"] in {"queued", "processing"}
            or job.get("_saving")
        ):
            raise HTTPException(409, "Дождись окончания обработки.")
        set_job(
            job,
            face_status="queued",
            face_times=[],
            face_progress=0,
            face_message="Загружаю фото…",
        )
    ref = job["directory"] / ("reference" + ext)
    try:
        await save_file(request, image, ref, 10 * 1024 * 1024)
    except BaseException:
        set_job(job, face_status="idle")
        raise
    request.app.state.pool.submit(match, job, ref)
    return {"ok": True}


@router.delete("/api/jobs/{id}")
def remove(id: str):
    with lock:
        job = get(id)
        if (
            job["status"] in ACTIVE
            or job["face_status"] in {"queued", "processing"}
            or job.get("exporting")
            or job.get("_saving")
        ):
            raise HTTPException(409, "Дождись обработки перед удалением.")
        try:
            old = job.get("_transient_directory")
            if old is not None and old.exists():
                shutil.rmtree(old)
            if job["directory"].exists():
                shutil.rmtree(job["directory"])
        except PermissionError:
            raise HTTPException(409, "Останови видео и попробуй ещё раз.")
        del jobs[id]
        from clip_search import clear_search_cache

        clear_search_cache()
    return {"ok": True}


@router.get("/api/jobs/{id}/clip")
def export_clip(id: str, start: float, end: float, request: Request):
    import math

    from starlette.background import BackgroundTask

    if request.headers.get("sec-fetch-site") in {"cross-site", "same-site"}:
        raise HTTPException(403, "Скачай клип со страницы ClipFind.")
    job = get(id)
    with lock:
        if job["status"] != "ready" or job.get("_saving"):
            raise HTTPException(409, "Дождись окончания распознавания или сохранения.")
        duration = job["duration"]
        if not (
            math.isfinite(start)
            and math.isfinite(end)
            and 0 <= start < end <= duration + 0.01
        ):
            raise HTTPException(
                400,
                "Начало и конец должны быть внутри видео; конец должен быть позже начала.",
            )
        end = min(duration, end)
        if end - start < 0.2 or end - start > 300:
            raise HTTPException(400, "Длина клипа: от 0,2 секунды до 5 минут.")
        if any(other.get("exporting") for other in jobs.values()):
            raise HTTPException(
                409, "Уже готовится другой клип. Попробуй через несколько секунд."
            )
        require_disk(request.app.state.storage, EXPORT_BUDGET + DISK_MARGIN)
        job["exporting"] = True
    target = Path(request.app.state.storage) / (uuid.uuid4().hex + ".mp4")
    try:
        run(
            [
                "ffmpeg",
                "-nostdin",
                "-hide_banner",
                "-v",
                "error",
                "-ss",
                f"{start:.6f}",
                "-i",
                str(job["path"]),
                "-t",
                f"{end - start:.6f}",
                "-map",
                "0:v:0",
                "-map",
                "0:a:0?",
                "-sn",
                "-dn",
                "-vf",
                "pad=ceil(iw/2)*2:ceil(ih/2)*2",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "19",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "160k",
                "-movflags",
                "+faststart",
                "-map_metadata",
                "-1",
                "-map_chapters",
                "-1",
                "-fs",
                str(EXPORT_BUDGET),
                str(target),
            ],
            300,
        )
        if not target.is_file() or target.stat().st_size < 128:
            raise OSError("FFmpeg produced no usable output")
        actual = float(
            run(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration",
                    "-of",
                    "default=nw=1:nk=1",
                    str(target),
                ],
                20,
            )
        )
        if not math.isfinite(actual) or actual + 0.2 < end - start:
            raise OSError(
                "FFmpeg output was truncated or the export size cap was reached"
            )
    except subprocess.TimeoutExpired:
        target.unlink(missing_ok=True)
        raise HTTPException(
            504, "Клип не успел сохраниться. Попробуй выбрать более короткий фрагмент."
        )
    except (OSError, ValueError, subprocess.CalledProcessError):
        target.unlink(missing_ok=True)
        log.exception("Clip export failed")
        raise HTTPException(
            422, "Не удалось вырезать клип. Попробуй MP4 с дорожкой видео."
        )
    finally:
        set_job(job, exporting=False)
    return FileResponse(
        target,
        media_type="video/mp4",
        filename="ClipFind-clip.mp4",
        background=BackgroundTask(target.unlink, missing_ok=True),
    )
