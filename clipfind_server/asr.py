"""Local speech inference and audio subprocess lifecycle."""

import os
import subprocess
from pathlib import Path
from time import monotonic

from fastapi import HTTPException

from .config import MAX_SECONDS, WORKSPACE_RESERVE
from .state import (
    Cancelled,
    check_cancel,
    lock,
    log,
    progress_step,
    ready_job,
    require_disk,
    set_job,
)

model = None
device = None


def model_path():
    override = os.getenv("CLIPFIND_MODEL_PATH")
    if override:
        if not (Path(override) / "model.bin").is_file():
            raise RuntimeError("В папке модели нет model.bin.")
        return override
    from huggingface_hub import snapshot_download

    return snapshot_download(
        "mobiuslabsgmbh/faster-whisper-large-v3-turbo",
        revision="0a363e9161cbc7ed1431c9597a8ceaf0c4f78fcf",
        local_files_only=True,
        allow_patterns=["*.json", "*.bin", "*.txt"],
    )


def load_model(preferred=None):
    global model, device
    import ctypes

    import ctranslate2
    from faster_whisper import WhisperModel

    preferred = preferred or os.getenv("CLIPFIND_ASR_DEVICE")
    if os.name == "nt" and not preferred:
        try:
            ctypes.WinDLL("cublas64_12.dll")
            ctypes.WinDLL("cudnn64_9.dll")
        except OSError:
            preferred = "cpu"
    if preferred:
        device = preferred
    else:
        try:
            device = "cuda" if ctranslate2.get_cuda_device_count() else "cpu"
        except Exception:
            device = "cpu"
    model = WhisperModel(
        model_path(),
        device=device,
        compute_type="float16" if device == "cuda" else "int8",
        local_files_only=True,
        cpu_threads=6,
    )


def run_cancellable(job, args, timeout):
    start = monotonic()
    flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    check_cancel(job)
    with subprocess.Popen(
        args,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=flags,
    ) as proc:
        try:
            while True:
                check_cancel(job)
                remaining = timeout - (monotonic() - start)
                if remaining <= 0:
                    raise subprocess.TimeoutExpired(args, timeout)
                try:
                    out, err = proc.communicate(timeout=min(0.4, remaining))
                except subprocess.TimeoutExpired:
                    continue
                check_cancel(job)
                if proc.returncode:
                    raise subprocess.CalledProcessError(proc.returncode, args, out, err)
                return out.strip()
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.communicate()


def clean_failed_job(job):
    # Only the application-created input and audio under this transient job.
    for path in (job["path"], job["directory"] / "sound.wav"):
        try:
            path.unlink(missing_ok=True)
        except OSError:
            log.warning("Could not remove temporary ClipFind file", exc_info=True)
    try:
        job["directory"].rmdir()
    except OSError:
        pass


def finish_failed(job, status, message):
    clean_failed_job(job)
    set_job(job, status=status, message=message, segments=[])


def transcribe(job):
    audio = job["directory"] / "sound.wav"
    try:
        check_cancel(job)
        require_disk(job["directory"], WORKSPACE_RESERVE)
        with lock:
            check_cancel(job)
            job["status"] = "processing"
        set_job(job, progress=6, message="Проверяю видео и извлекаю звук…")
        try:
            duration = float(
                run_cancellable(
                    job,
                    [
                        "ffprobe",
                        "-v",
                        "error",
                        "-show_entries",
                        "format=duration",
                        "-of",
                        "default=nw=1:nk=1",
                        str(job["path"]),
                    ],
                    20,
                )
            )
        except (subprocess.SubprocessError, ValueError):
            raise ValueError("Не удалось прочитать видео. Попробуй MP4 (H.264).")
        if not 0 < duration <= MAX_SECONDS:
            raise ValueError("Запись должна быть не длиннее двух часов.")
        try:
            run_cancellable(
                job,
                [
                    "ffmpeg",
                    "-nostdin",
                    "-v",
                    "error",
                    "-i",
                    str(job["path"]),
                    "-vn",
                    "-ac",
                    "1",
                    "-ar",
                    "16000",
                    str(audio),
                ],
                300,
            )
        except subprocess.SubprocessError:
            raise ValueError("Не удалось прочитать аудиодорожку.")
        set_job(job, progress=14, message="Распознаю речь локально…")
        import wave

        import numpy as np

        from local_fastconformer import available as fast_available
        from local_fastconformer import segments as fast_segments

        with wave.open(str(audio), "rb") as source:
            pcm = (
                np.frombuffer(
                    source.readframes(source.getnframes()), dtype="<i2"
                ).astype(np.float32)
                / 32768.0
            )
        check_cancel(job)
        if job["language"] in {"kk", "kk-ru"} and fast_available():
            set_job(
                job,
                asr_model="FastConformer",
                message="Распознаю казахскую и русскую речь локально…"
                if job["language"] == "kk-ru"
                else "Распознаю казахскую речь локально…",
            )
            rows = fast_segments(pcm, duration, lambda p: progress_step(job, p))
            ready_job(
                job,
                segments=rows,
                duration=duration,
                detected_language="kk" if job["language"] == "kk" else None,
                message="Готово" if rows else "Разборчивой речи не найдено.",
            )
            return
        set_job(job, asr_model="Whisper large-v3-turbo")

        def recognize():
            if model is None:
                load_model()

            stream, info = model.transcribe(
                pcm,
                language=None if job["language"] == "auto" else job["language"],
                vad_filter=True,
                beam_size=3,
                condition_on_previous_text=False,
            )
            rows = []
            for s in stream:
                if s.text.strip():
                    rows.append(
                        dict(
                            start=round(s.start, 2),
                            end=round(min(duration, s.end), 2),
                            text=s.text.strip(),
                        )
                    )
                progress_step(job, max(15, min(97, int(14 + 83 * s.end / duration))))
            return rows, info.language

        try:
            rows, lang = recognize()
        except Exception as e:
            if device != "cuda" or not any(
                k in str(e).lower()
                for k in ("cuda", "cudnn", "cublas", "dll", "library")
            ):
                raise
            load_model("cpu")
            set_job(job, message="CUDA недоступна, распознаю на процессоре…")
            rows, lang = recognize()
        ready_job(
            job,
            segments=rows,
            duration=duration,
            detected_language=lang,
            message="Готово" if rows else "Разборчивой речи не найдено.",
        )
    except Cancelled:
        finish_failed(job, "cancelled", "Обработка отменена.")
    except Exception as e:
        if job.get("_cancel") is not None and job["_cancel"].is_set():
            finish_failed(job, "cancelled", "Обработка отменена.")
        else:
            log.exception("ASR processing failed")
            message = (
                e.detail
                if isinstance(e, HTTPException)
                else str(e)
                if isinstance(e, ValueError)
                else "Не удалось обработать видео."
            )
            finish_failed(job, "error", message)
    finally:
        try:
            audio.unlink(missing_ok=True)
        except OSError:
            log.warning("Could not remove temporary ClipFind audio", exc_info=True)
