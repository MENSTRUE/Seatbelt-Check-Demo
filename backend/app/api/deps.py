from fastapi import HTTPException, Request

from app.inference.yolo_onnx import YoloOnnxDetector


def get_detector(request: Request) -> YoloOnnxDetector:
    det = getattr(request.app.state, "detector", None)
    if det is None:
        raise HTTPException(503, f"Model is not loaded: {getattr(request.app.state, 'model_error', 'unknown error')}")
    return det
