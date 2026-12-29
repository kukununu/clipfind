"""Paths, operating limits and environment-backed settings."""

import os
from pathlib import Path

root = Path(__file__).resolve().parent.parent
web = root / "web"
port = int(os.getenv("CLIPFIND_PORT", "8876"))
LANGUAGES = {"auto", "kk", "ru", "en", "kk-ru"}
video_types = {".mp4": "video/mp4", ".webm": "video/webm", ".mov": "video/quicktime"}
face_models = root / "models" / "faces"
MIB = 1024 * 1024
MAX_SECONDS = 7200
AUDIO_BUDGET = MAX_SECONDS * 16000 * 2 + MIB
EXPORT_BUDGET = 512 * MIB
DISK_MARGIN = 512 * MIB
WORKSPACE_RESERVE = AUDIO_BUDGET + EXPORT_BUDGET + DISK_MARGIN
try:
    limit = int(os.getenv("CLIPFIND_UPLOAD_LIMIT_MIB", "4096")) * MIB
    if not 1 * MIB <= limit <= 32768 * MIB:
        raise ValueError
except ValueError as exc:
    raise RuntimeError("CLIPFIND_UPLOAD_LIMIT_MIB must be 1–32768") from exc
ACTIVE = {"uploading", "queued", "processing", "cancelling"}
TERMINAL = {"cancelled", "error"}
