# Backend — Seatbelt Check Demo API

**Status: implemented and tested locally (pytest, 10 tests passing against the real ONNX model).**
FastAPI service that runs the verified YOLO11n ONNX export with ONNX Runtime (CPU). No PyTorch or Ultralytics needed at runtime.

## What the model is (and is not)
| Item | Value (source) |
|---|---|
| Task | Object detection, 2 classes: `0 seatbelt`, `1 no_seatbelt` (ONNX metadata `names`) |
| File | `models/champion_best.onnx`, SHA-256 `934d5fdd…a4d4` (matches `reports/onnx_verification.json`) |
| Input / output | `images [1,3,640,640]` float32 0–1 RGB → `output0 [1,6,8400]` (cx, cy, w, h, 2 class scores) |
| Selection | `baseline` (YOLO11n) chosen on validation (`reports/champion.json`) |
| Test metrics | `reports/retained_test_metrics.json` — protocol: *retained source test; unknown prior exposure* |

The API also returns an **image-level verdict** (`no_seatbelt` / `seatbelt` / `inconclusive`). This is a derived rule on top of the detections and has **no separately measured accuracy**.

## Architecture
```text
backend/app
├── main.py                 # app factory, CORS, model loading in lifespan
├── core/config.py          # env-based settings (reads repo-root .env if present)
├── inference/yolo_onnx.py  # letterbox (114 pad) -> ONNX Runtime -> class-aware NMS -> rescale
├── schemas/prediction.py   # Pydantic response contracts
├── services/predictor.py   # upload validation, verdict rule, report-backed model card
└── api/routes/             # health.py, model.py, predict.py  (all under /api)
```
If the model fails to load, the API still starts and `/api/health` reports `degraded` with the reason.

## Endpoints
| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | `{status, model_loaded, detail}` |
| GET | `/api/model` | classes, input shape, SHA-256 + match with reports, validation/test metrics, claim boundaries |
| POST | `/api/predict?conf=0.25&iou=0.45` | multipart `file` → verdict, detections (pixel xyxy in the original image), counts, timing |

Example response (real output on `assets/examples/test_prediction_01.jpg`):
```json
{"verdict": "seatbelt",
 "detections": [{"class_id": 0, "class_name": "seatbelt", "confidence": 0.5876,
                 "box": {"x1": 261.2, "y1": 156.5, "x2": 408.4, "y2": 352.9}}],
 "counts": {"seatbelt": 1, "no_seatbelt": 0},
 "image": {"width": 640, "height": 640, "format": "JPEG"}}
```
Errors: `400` empty/corrupt image, `413` too large, `415` wrong type, `422` invalid thresholds, `503` model not loaded.

## Input validation and privacy
- JPEG/PNG/WebP only, checked by MIME type **and** decoded format; max 8 MB and 40 MP (configurable).
- EXIF orientation applied; images are processed in memory and never written to disk or logged.

## Configuration (`.env` at repo root, all optional)
| Variable | Default |
|---|---|
| `MODEL_PATH` | `models/champion_best.onnx` |
| `REPORTS_DIR` | `reports` |
| `MAX_UPLOAD_MB` / `MAX_IMAGE_PIXELS` | `8` / `40000000` |
| `DEFAULT_CONF` / `DEFAULT_IOU` / `MAX_DETECTIONS` | `0.25` / `0.45` / `100` |
| `CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000` |

## Run (Windows PowerShell)
```powershell
cd backend
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
# open http://127.0.0.1:8000/docs
```
Or use the interactive launcher: `powershell -ExecutionPolicy Bypass -File .\scripts\run.ps1`.

## Tests
`tests/test_api.py` covers health, model card vs reports (SHA match, classes, input shape), real-image prediction with box bounds, threshold monotonicity, blank image, wrong type, corrupt, empty and invalid threshold. `tests/test_inference.py` checks NMS.
Verified 2026-12-09 on Linux, Python 3.12: **10 passed**. Not yet run on Windows by the maintainer.

## Known limitations
- Letterbox uses Pillow bilinear resize; Ultralytics uses OpenCV, so scores can differ slightly (observed ≈0.55 vs 0.59 on one example).
- CPU inference only (~70–110 ms per image in testing).
- Verdict rule is unevaluated; test metrics have unknown prior exposure; single data source.
