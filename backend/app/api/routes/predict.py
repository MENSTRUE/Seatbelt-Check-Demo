from fastapi import APIRouter, Depends, File, Query, Request, UploadFile
from fastapi.concurrency import run_in_threadpool

from app.api.deps import get_detector
from app.inference.yolo_onnx import YoloOnnxDetector
from app.schemas.prediction import ErrorResponse, PredictionResponse
from app.services.predictor import DISCLAIMER, VERDICT_RULE, decide, read_upload

router = APIRouter(tags=["predict"])


@router.post("/predict", response_model=PredictionResponse,
             responses={400: {"model": ErrorResponse}, 413: {"model": ErrorResponse},
                        415: {"model": ErrorResponse}, 503: {"model": ErrorResponse}})
async def predict(request: Request,
                  file: UploadFile = File(..., description="Cabin image (JPEG, PNG or WebP)"),
                  conf: float | None = Query(None, ge=0.01, le=0.99),
                  iou: float | None = Query(None, ge=0.05, le=0.95),
                  detector: YoloOnnxDetector = Depends(get_detector)) -> dict:
    settings = request.app.state.settings
    conf = settings.default_conf if conf is None else conf
    iou = settings.default_iou if iou is None else iou
    img, fmt = await read_upload(file, settings)
    dets, timing = await run_in_threadpool(detector.predict, img, conf, iou, settings.max_detections)
    counts = {name: 0 for name in detector.names.values()}
    for d in dets:
        counts[d.class_name] = counts.get(d.class_name, 0) + 1
    return {
        "verdict": decide(dets), "verdict_rule": VERDICT_RULE,
        "detections": [{"class_id": d.class_id, "class_name": d.class_name, "confidence": round(d.confidence, 4),
                        "box": {"x1": round(d.x1, 1), "y1": round(d.y1, 1), "x2": round(d.x2, 1), "y2": round(d.y2, 1)}}
                       for d in dets],
        "counts": counts,
        "image": {"width": img.width, "height": img.height, "format": fmt},
        "thresholds": {"conf": conf, "iou": iou},
        "timing_ms": {k: round(v, 2) for k, v in timing.items()},
        "model_sha256": detector.sha256,
        "disclaimer": DISCLAIMER,
    }
