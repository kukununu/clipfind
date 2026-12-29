"""ClipFind FastAPI application entry point (uvicorn app:app)."""

import tempfile
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

from clipfind_server import media, projects, system, uploads
from clipfind_server.asr import model_path as model_path
from clipfind_server.config import MIB, WORKSPACE_RESERVE, limit, port
from clipfind_server.state import disk_ok, jobs


@asynccontextmanager
async def lifecycle(app):
    with tempfile.TemporaryDirectory(prefix="clipfind-") as directory:
        app.state.storage = Path(directory)
        app.state.projects = projects.project_home()
        app.state.projects.mkdir(parents=True, exist_ok=True)
        projects.restore_projects(app.state.projects)
        app.state.pool = ThreadPoolExecutor(1)
        try:
            yield
        finally:
            app.state.pool.shutdown(wait=True, cancel_futures=True)
            jobs.clear()


app = FastAPI(lifespan=lifecycle, docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])
for router in (system.router, uploads.router, media.router, projects.router):
    app.include_router(router)


@app.middleware("http")
async def guard(request, call):
    if request.method not in {"GET", "HEAD"}:
        origin = request.headers.get("origin")
        if (
            origin
            and origin not in {f"http://localhost:{port}", f"http://127.0.0.1:{port}"}
        ) or request.headers.get("sec-fetch-site") in {"same-site", "cross-site"}:
            return JSONResponse({"detail": "Недопустимый источник запроса."}, 403)
        cap = (10 * MIB if request.url.path.endswith("/face") else limit) + 65536
        declared = request.headers.get("content-length")
        if declared is not None and (
            not declared.isascii() or not declared.isdecimal() or len(declared) > 15
        ):
            return JSONResponse({"detail": "Некорректный размер запроса."}, 400)
        if declared is not None and int(declared) > cap:
            return JSONResponse(
                {"detail": f"Файл слишком большой. Лимит видео: {limit / MIB:g} МиБ."},
                413,
            )
        # Legacy multipart is spooled by Starlette before the handler runs.
        if request.url.path == "/api/jobs" and request.method == "POST" and declared:
            if not disk_ok(
                request.app.state.storage, 2 * int(declared) + WORKSPACE_RESERVE
            ):
                return JSONResponse(
                    {"detail": "Недостаточно места для загрузки, звука и клипов."}, 507
                )
    r = await call(request)
    r.headers["Cache-Control"] = "no-store"
    r.headers["X-Content-Type-Options"] = "nosniff"
    return r
