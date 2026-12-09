"""Seatbelt Check Demo — FastAPI inference service."""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import health, model, predict
from app.core.config import Settings, get_settings
from app.inference.yolo_onnx import YoloOnnxDetector

log = logging.getLogger("seatbelt")


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.settings = settings
        app.state.detector = None
        try:
            app.state.detector = YoloOnnxDetector(settings.model_path)
            log.info("Model loaded: %s (sha256 %s)", settings.model_path, app.state.detector.sha256[:12])
        except Exception as e:  # keep the API up and report the problem via /api/health
            app.state.model_error = f"{e.__class__.__name__}: {e}"
            log.error("Model failed to load: %s", app.state.model_error)
        yield

    app = FastAPI(title="Seatbelt Check Demo API", version="0.1.0", lifespan=lifespan,
                  description="Research prototype: YOLO11n seatbelt / no_seatbelt detection via ONNX Runtime.")
    app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_methods=["GET", "POST"],
                       allow_headers=["*"])
    for r in (health.router, model.router, predict.router):
        app.include_router(r, prefix="/api")
    return app


app = create_app()
