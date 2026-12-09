"""Runtime configuration from environment variables (optionally loaded from the repo-root .env)."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]

try:  # .env is optional
    from dotenv import load_dotenv

    load_dotenv(REPO_ROOT / ".env")
except ImportError:  # pragma: no cover
    pass


def _resolve(path_str: str) -> Path:
    p = Path(path_str)
    return p if p.is_absolute() else (REPO_ROOT / p).resolve()


def _csv(value: str) -> list[str]:
    return [v.strip() for v in value.split(",") if v.strip()]


@dataclass(frozen=True)
class Settings:
    app_env: str = field(default_factory=lambda: os.getenv("APP_ENV", "development"))
    model_path: Path = field(default_factory=lambda: _resolve(os.getenv("MODEL_PATH") or "models/champion_best.onnx"))
    reports_dir: Path = field(default_factory=lambda: _resolve(os.getenv("REPORTS_DIR") or "reports"))
    max_upload_mb: float = field(default_factory=lambda: float(os.getenv("MAX_UPLOAD_MB", "8")))
    max_image_pixels: int = field(default_factory=lambda: int(os.getenv("MAX_IMAGE_PIXELS", str(40_000_000))))
    default_conf: float = field(default_factory=lambda: float(os.getenv("DEFAULT_CONF", "0.25")))
    default_iou: float = field(default_factory=lambda: float(os.getenv("DEFAULT_IOU", "0.45")))
    max_detections: int = field(default_factory=lambda: int(os.getenv("MAX_DETECTIONS", "100")))
    cors_origins: list[str] = field(default_factory=lambda: _csv(
        os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000")))
    allowed_content_types: tuple[str, ...] = ("image/jpeg", "image/png", "image/webp")


def get_settings() -> Settings:
    return Settings()
