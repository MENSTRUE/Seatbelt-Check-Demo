from fastapi import APIRouter, Request

from app.schemas.prediction import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health(request: Request) -> HealthResponse:
    loaded = getattr(request.app.state, "detector", None) is not None
    return HealthResponse(status="ok" if loaded else "degraded", model_loaded=loaded,
                          detail=None if loaded else getattr(request.app.state, "model_error", None))
