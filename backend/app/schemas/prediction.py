from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

Verdict = Literal["no_seatbelt", "seatbelt", "inconclusive"]


class Box(BaseModel):
    x1: float
    y1: float
    x2: float
    y2: float


class DetectionOut(BaseModel):
    class_id: int
    class_name: str
    confidence: float = Field(ge=0, le=1)
    box: Box


class ImageInfo(BaseModel):
    width: int
    height: int
    format: str


class PredictionResponse(BaseModel):
    verdict: Verdict
    verdict_rule: str
    detections: list[DetectionOut]
    counts: dict[str, int]
    image: ImageInfo
    thresholds: dict[str, float]
    timing_ms: dict[str, float]
    model_sha256: str
    disclaimer: str


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    model_loaded: bool
    detail: str | None = None


class ModelInfoResponse(BaseModel):
    task: str
    architecture: str
    classes: dict[int, str]
    input_shape: list
    model_file: str
    model_sha256: str
    sha256_matches_report: bool | None
    ultralytics_version: str | None
    export_date: str | None
    license_note: str
    validation_metrics: dict | None
    test_metrics: dict | None
    onnx_verification: dict | None
    claim_boundaries: list[str]


class ErrorResponse(BaseModel):
    detail: str
