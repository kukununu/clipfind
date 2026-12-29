"""Saved projects, transcript edits, and transcript search."""

import os
import shutil
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from .config import video_types
from .state import get, jobs, lock, log, public_job

router = APIRouter()
SAVE_KEYS = (
    "id",
    "filename",
    "language",
    "detected_language",
    "asr_model",
    "duration",
    "segments",
    "saved_at",
    "updated_at",
)


def project_home():
    return (
        Path(
            os.getenv("CLIPFIND_PROJECTS_DIR")
            or (Path(os.getenv("LOCALAPPDATA", Path.home())) / "ClipFind" / "Projects")
        )
        .expanduser()
        .resolve()
    )


def now_iso():
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).isoformat()


def write_project(path, job):
    import json

    output = {k: job.get(k) for k in SAVE_KEYS}
    output["video"] = job["path"].name
    output["schema"] = 1
    draft = path / "project.json.next"
    with draft.open("w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        f.flush()
        os.fsync(f.fileno())
    os.replace(draft, path / "project.json")


def restore_projects(base):
    import json
    import math
    import re

    for directory in base.iterdir():
        if (
            directory.is_symlink()
            or directory.is_junction()
            or not directory.is_dir()
            or directory.resolve().parent != base
            or not re.fullmatch("[0-9a-f]{32}", directory.name)
        ):
            continue
        meta = directory / "project.json"
        if not meta.is_file() or meta.is_symlink():
            continue
        try:
            doc = json.loads(meta.read_text(encoding="utf-8"))
            if doc["schema"] != 1 or doc["id"] != directory.name:
                continue
            if doc["video"] not in {"video" + ext for ext in video_types}:
                continue
            media = directory / doc["video"]
            if not media.is_file() or media.is_symlink():
                continue
            dur = float(doc["duration"])
            if not math.isfinite(dur) or not 0 < dur <= 7200:
                continue
            segs = doc["segments"]
            if not isinstance(segs, list) or len(segs) > 100000:
                continue
            for row in segs:
                if (
                    not isinstance(row["text"], str)
                    or not 0 <= row["start"] <= row["end"] <= dur + 0.01
                ):
                    raise ValueError("invalid segment")
            clean = {k: doc.get(k) for k in SAVE_KEYS}
            clean.update(
                path=media,
                directory=directory,
                status="ready",
                saved=True,
                progress=100,
                message="Открыт сохранённый проект.",
                face_times=[],
                face_status="idle",
                face_message="",
            )
            jobs[clean["id"]] = clean
        except (OSError, ValueError, TypeError, KeyError, OverflowError):
            log.warning("Skipping unreadable local ClipFind project")


@router.get("/api/projects")
def saved_projects():
    visible = (
        "id",
        "filename",
        "duration",
        "language",
        "detected_language",
        "saved_at",
        "updated_at",
    )
    with lock:
        return {
            "projects": [
                {k: j.get(k) for k in visible}
                for j in sorted(
                    jobs.values(),
                    key=lambda item: item.get("updated_at") or "",
                    reverse=True,
                )
                if j.get("saved")
            ]
        }


@router.post("/api/jobs/{id}/save")
def save_project(id: str, request: Request):
    job = get(id)
    with lock:
        if (
            job["status"] != "ready"
            or job["face_status"] in {"queued", "processing"}
            or job.get("exporting")
            or job.get("_saving")
        ):
            raise HTTPException(409, "Дождись окончания обработки.")
        if job.get("saved"):
            return public_job(job)
        orig = job["directory"]
        source = job["path"]
        dest = request.app.state.projects / id
        if dest.exists():
            raise HTTPException(409, "Такой проект уже есть на диске.")
        job["_saving"] = True
    tmp = request.app.state.projects / (id + ".pending")
    dest_created = False
    tmp_created = False
    try:
        if (
            shutil.disk_usage(request.app.state.projects).free
            < source.stat().st_size + 100 * 1024 * 1024
        ):
            raise HTTPException(507, "На диске мало места для сохранения копии видео.")
        tmp.mkdir()
        tmp_created = True
        newfile = tmp / source.name
        shutil.copyfile(source, newfile)
        stamp = now_iso()
        snapshot = dict(job, path=newfile, saved_at=stamp, updated_at=stamp)
        write_project(tmp, snapshot)
        os.replace(tmp, dest)
        dest_created = True
        with lock:
            job.update(
                directory=dest,
                path=dest / source.name,
                saved=True,
                saved_at=stamp,
                updated_at=stamp,
            )
            try:
                shutil.rmtree(orig)
            except OSError:
                job["_transient_directory"] = orig
            return public_job(job)
    except HTTPException:
        raise
    except OSError:
        log.exception("Local project save failed")
        raise HTTPException(
            500,
            "Не удалось сохранить проект на диск. Проверь свободное место и права доступа.",
        )
    finally:
        if (
            tmp_created
            and not dest_created
            and tmp.exists()
            and not tmp.is_symlink()
            and not tmp.is_junction()
        ):
            try:
                shutil.rmtree(tmp)
            except OSError:
                log.warning("Could not remove incomplete save", exc_info=True)
        with lock:
            job.pop("_saving", None)


class TranscriptEdit(BaseModel):
    text: str = Field(..., min_length=1, max_length=4000)


@router.patch("/api/jobs/{id}/segments/{index}")
def edit_segment(id: str, index: int, payload: TranscriptEdit):
    text = payload.text.strip()
    if not text:
        raise HTTPException(400, "Реплика не может быть пустой.")
    job = get(id)
    with lock:
        if job["status"] != "ready" or job.get("_saving"):
            raise HTTPException(409, "Дождись окончания обработки.")
        if not 0 <= index < len(job["segments"]):
            raise HTTPException(404, "Реплика не найдена.")
        rows = list(job["segments"])
        rows[index] = dict(rows[index], text=text)
        stamp = now_iso()
        if job.get("saved"):
            try:
                write_project(
                    job["directory"], dict(job, segments=rows, updated_at=stamp)
                )
            except OSError:
                raise HTTPException(500, "Не удалось сохранить исправление.")
            try:
                (job["directory"] / "semantic-index.npz").unlink(missing_ok=True)
            except OSError:
                pass
        job.update(segments=rows, updated_at=stamp)
        from clip_search import clear_search_cache

        clear_search_cache()
        return public_job(job)


class TranscriptQuery(BaseModel):
    query: str = Field(..., min_length=1, max_length=400)
    mode: str = "forms"
    limit: int = Field(20, ge=1, le=50)


@router.post("/api/jobs/{id}/search")
def search_project(id: str, payload: TranscriptQuery):
    if payload.mode not in {"exact", "forms", "semantic"}:
        raise HTTPException(400, "Выбери способ поиска.")
    query = payload.query.strip()
    if not query:
        raise HTTPException(400, "Введи слово или фразу.")
    job = get(id)
    with lock:
        if job["status"] != "ready":
            raise HTTPException(409, "Сначала распознай речь.")
        rows = job["segments"]
        lang = job.get("detected_language") or job.get("language") or "auto"
        index_file = (
            job["directory"] / "semantic-index.npz"
            if job.get("saved") and payload.mode == "semantic"
            else None
        )
    from clip_search import search, semantic_ready

    if payload.mode == "semantic" and not semantic_ready():
        raise HTTPException(503, "Локальная модель поиска по смыслу не установлена.")
    try:
        results = search(
            rows, query, payload.mode, lang, payload.limit, index_file=index_file
        )
    except ValueError:
        raise HTTPException(400, "Сократи запрос до 50 слов.")
    except (RuntimeError, OSError):
        log.exception("Local transcript search failed")
        raise HTTPException(
            503, "Не удалось выполнить поиск. Попробуй поиск по словам."
        )
    return {"matches": results, "mode": payload.mode}
