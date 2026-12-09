from fastapi import APIRouter, Depends, Request

from app.api.deps import get_detector
from app.inference.yolo_onnx import YoloOnnxDetector
from app.schemas.prediction import ModelInfoResponse
from app.services.predictor import model_card

router = APIRouter(tags=["model"])


@router.get("/model", response_model=ModelInfoResponse)
def model_info(request: Request, detector: YoloOnnxDetector = Depends(get_detector)) -> dict:
    return model_card(detector, request.app.state.settings)
