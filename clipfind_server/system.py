"""Frontend assets, readiness checks, and benchmark reporting."""

import shutil
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from . import asr
from .config import limit, root, web
from .media import face_ready
from .state import get, lock, public_job

router = APIRouter()


@router.get("/")
def index():
    return FileResponse(web / "index.html")


@router.get("/{filename}")
def static(filename: str):
    if (
        filename
        not in {"styles.css", "style.css", "app.js", "script.js", "favicon.svg"}
        or not (web / filename).exists()
    ):
        raise HTTPException(404)
    return FileResponse(web / filename)


@router.get("/api/status")
def health():
    try:
        import faster_whisper  # noqa: F401  (verify the runtime can import it)

        ready = (
            (Path(asr.model_path()) / "model.bin").exists()
            and bool(shutil.which("ffmpeg"))
            and bool(shutil.which("ffprobe"))
        )
    except Exception:
        ready = False
    from clip_search import semantic_ready
    from local_fastconformer import available

    return dict(
        semantic=semantic_ready(),
        asr=ready
        or (
            available()
            and bool(shutil.which("ffmpeg"))
            and bool(shutil.which("ffprobe"))
        ),
        face=face_ready(),
        asr_device=asr.device,
        fastconformer=available(),
        mixed_beta=available(),
        upload_limit_bytes=limit,
    )


@router.get("/api/jobs/{id}")
def progress(id: str):
    job = get(id)
    with lock:
        return public_job(job)


@router.get("/api/benchmark")
def benchmark():
    import json

    out = {}
    for key, name in [
        ("face", "face_benchmark_results.json"),
        ("asr", "benchmark_asr.json"),
        ("app", "benchmark_app.json"),
        ("asr_small", "benchmark_asr_small.json"),
        ("asr_en", "benchmark_asr_en.json"),
        ("asr_fastconformer", "benchmark_asr_fastconformer.json"),
        ("asr_fastconformer_app", "benchmark_asr_fastconformer_app.json"),
        ("asr_codeswitch", "benchmark_asr_codeswitch.json"),
        ("asr_sybyrla", "benchmark_asr_sybyrla_community.json"),
    ]:
        source = root / "benchmarks" / name
        if source.is_file():
            try:
                out[key] = json.loads(source.read_text(encoding="utf-8-sig"))
            except (OSError, ValueError):
                pass
    english = out.get("asr_en", {}).get("test_seconds_by_language", {}).get("en")
    if english and "asr" in out:
        out["asr"].setdefault("test_seconds_by_language", {})["en"] = english
    return out
