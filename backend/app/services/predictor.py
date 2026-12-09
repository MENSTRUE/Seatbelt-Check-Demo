"""Business logic: upload validation, image decoding, verdict rule, report-backed model card."""
from __future__ import annotations

import io
import json
from pathlib import Path

from fastapi import HTTPException, UploadFile
from PIL import Image, ImageOps, UnidentifiedImageError

from app.core.config import Settings
from app.inference.yolo_onnx import Detection, YoloOnnxDetector

VERDICT_RULE = ("Derived image-level rule (not separately evaluated): any 'no_seatbelt' box >= conf -> no_seatbelt; "
                "else any 'seatbelt' box -> seatbelt; else inconclusive.")
DISCLAIMER = ("Research prototype. Detections come from a YOLO11n model evaluated on a retained source test split "
              "with unknown prior exposure. Not a certified safety or enforcement system.")


async def read_upload(file: UploadFile, settings: Settings) -> tuple[Image.Image, str]:
    if file.content_type not in settings.allowed_content_types:
        raise HTTPException(415, f"Unsupported file type '{file.content_type}'. Use JPEG, PNG or WebP.")
    max_bytes = int(settings.max_upload_mb * 1024 * 1024)
    data = await file.read(max_bytes + 1)
    if len(data) == 0:
        raise HTTPException(400, "The uploaded file is empty.")
    if len(data) > max_bytes:
        raise HTTPException(413, f"File is larger than {settings.max_upload_mb:g} MB.")
    try:
        with Image.open(io.BytesIO(data)) as probe:
            probe.verify()
        img = Image.open(io.BytesIO(data))
        fmt = (img.format or "").upper()
        if fmt not in {"JPEG", "PNG", "WEBP"}:
            raise HTTPException(415, f"Decoded format '{fmt}' is not allowed.")
        if img.width * img.height > settings.max_image_pixels:
            raise HTTPException(413, "Image resolution is too large.")
        img = ImageOps.exif_transpose(img).convert("RGB")
    except HTTPException:
        raise
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as e:
        raise HTTPException(400, f"Could not decode the image: {e.__class__.__name__}.") from e
    return img, fmt


def decide(dets: list[Detection]) -> str:
    names = {d.class_name for d in dets}
    if "no_seatbelt" in names:
        return "no_seatbelt"
    if "seatbelt" in names:
        return "seatbelt"
    return "inconclusive"


def _read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def model_card(detector: YoloOnnxDetector, settings: Settings) -> dict:
    champion = _read_json(settings.reports_dir / "champion.json")
    test = _read_json(settings.reports_dir / "retained_test_metrics.json")
    onnx_ver = _read_json(settings.reports_dir / "onnx_verification.json")

    def named(ap: dict | None) -> dict | None:
        if not ap:
            return None
        return {detector.names.get(int(k), k): v for k, v in ap.items()}

    def metrics(src: dict | None, extra: dict) -> dict | None:
        if not src:
            return None
        keys = ["map50", "map50_95", "map75", "precision", "recall"]
        return {**{k: src.get(k) for k in keys}, "per_class_ap50_95": named(src.get("per_class_ap")), **extra}

    meta = detector.metadata
    return {
        "task": meta.get("task", "detect"),
        "architecture": "YOLO11n (Ultralytics) exported to ONNX, opset 17",
        "classes": detector.names,
        "input_shape": detector.input_shape,
        "model_file": detector.model_path.name,
        "model_sha256": detector.sha256,
        "sha256_matches_report": (onnx_ver.get("sha256") == detector.sha256) if onnx_ver else None,
        "ultralytics_version": meta.get("version"),
        "export_date": meta.get("date"),
        "license_note": "Model exported with Ultralytics (AGPL-3.0). Dataset licences: see docs/*/dataset_provenance.md.",
        "validation_metrics": metrics(champion, {"split": "val", "selected_as": champion.get("name") if champion else None}),
        "test_metrics": metrics(test, {"split": "test", "protocol": test.get("protocol") if test else None}),
        "onnx_verification": onnx_ver,
        "claim_boundaries": [
            "Object detection of seatbelt / no_seatbelt regions, not a trained image classifier.",
            "The image-level verdict is a derived rule and has no separately measured accuracy.",
            "Test split is a retained source split with unknown prior exposure, not a guaranteed blind set.",
            "Trained on a single public source (seat-belt-3qghu); other cameras and cabins may perform worse.",
            "Images are processed in memory and not stored by the API.",
        ],
    }
