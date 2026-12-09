"""YOLO (Ultralytics export, `end2end=False`) ONNX detector: letterbox -> ONNX Runtime -> NMS."""
from __future__ import annotations

import ast
import hashlib
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image


@dataclass
class Detection:
    class_id: int
    class_name: str
    confidence: float
    x1: float
    y1: float
    x2: float
    y2: float


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def nms(boxes: np.ndarray, scores: np.ndarray, iou_thr: float) -> np.ndarray:
    """Greedy NMS on xyxy boxes. Returns kept indices sorted by score."""
    order = scores.argsort()[::-1]
    keep: list[int] = []
    x1, y1, x2, y2 = boxes.T
    areas = np.clip(x2 - x1, 0, None) * np.clip(y2 - y1, 0, None)
    while order.size:
        i = order[0]
        keep.append(int(i))
        if order.size == 1:
            break
        rest = order[1:]
        xx1 = np.maximum(x1[i], x1[rest]); yy1 = np.maximum(y1[i], y1[rest])
        xx2 = np.minimum(x2[i], x2[rest]); yy2 = np.minimum(y2[i], y2[rest])
        inter = np.clip(xx2 - xx1, 0, None) * np.clip(yy2 - yy1, 0, None)
        iou = inter / (areas[i] + areas[rest] - inter + 1e-9)
        order = rest[iou <= iou_thr]
    return np.array(keep, dtype=np.int64)


class YoloOnnxDetector:
    def __init__(self, model_path: Path, providers: list[str] | None = None):
        if not model_path.exists():
            raise FileNotFoundError(f"Model not found: {model_path}")
        self.model_path = model_path
        self.sha256 = sha256_file(model_path)
        self.session = ort.InferenceSession(str(model_path), providers=providers or ["CPUExecutionProvider"])
        inp = self.session.get_inputs()[0]
        self.input_name = inp.name
        self.input_shape = list(inp.shape)
        meta = self.session.get_modelmeta().custom_metadata_map
        self.metadata = dict(meta)
        self.names: dict[int, str] = ast.literal_eval(meta["names"]) if "names" in meta else {}
        imgsz = ast.literal_eval(meta.get("imgsz", "[640, 640]"))
        self.imgsz = (int(imgsz[0]), int(imgsz[1]))  # (h, w)
        if meta.get("end2end", "False") == "True":
            raise ValueError("end2end (NMS-in-graph) exports are not supported by this decoder")
        out_shape = self.session.get_outputs()[0].shape
        expected = 4 + len(self.names)
        if len(out_shape) != 3 or out_shape[1] != expected:
            raise ValueError(f"Unexpected output shape {out_shape}; expected [1, {expected}, N]")

    # ---------- preprocessing ----------
    def letterbox(self, img: Image.Image) -> tuple[np.ndarray, float, tuple[int, int]]:
        th, tw = self.imgsz
        w, h = img.size
        r = min(th / h, tw / w)
        nw, nh = int(round(w * r)), int(round(h * r))
        dw, dh = (tw - nw) / 2, (th - nh) / 2
        left, top = int(round(dw - 0.1)), int(round(dh - 0.1))
        canvas = Image.new("RGB", (tw, th), (114, 114, 114))
        canvas.paste(img.resize((nw, nh), Image.BILINEAR), (left, top))
        x = np.asarray(canvas, dtype=np.float32).transpose(2, 0, 1)[None] / 255.0
        return np.ascontiguousarray(x), r, (left, top)

    # ---------- full pipeline ----------
    def predict(self, img: Image.Image, conf: float, iou: float, max_det: int = 100) -> tuple[list[Detection], dict]:
        t0 = time.perf_counter()
        x, r, (left, top) = self.letterbox(img)
        t1 = time.perf_counter()
        out = self.session.run(None, {self.input_name: x})[0]
        t2 = time.perf_counter()

        pred = out[0].T                     # (N, 4 + nc)
        cls_scores = pred[:, 4:]
        cls_ids = cls_scores.argmax(1)
        scores = cls_scores[np.arange(len(pred)), cls_ids]
        mask = scores >= conf
        dets: list[Detection] = []
        if mask.any():
            b, s, c = pred[mask, :4], scores[mask], cls_ids[mask]
            xyxy = np.stack([b[:, 0] - b[:, 2] / 2, b[:, 1] - b[:, 3] / 2,
                             b[:, 0] + b[:, 2] / 2, b[:, 1] + b[:, 3] / 2], 1)
            offset = c[:, None].astype(np.float32) * 4096.0      # class-aware NMS
            keep = nms(xyxy + offset, s, iou)[:max_det]
            w, h = img.size
            for i in keep:
                x1, y1, x2, y2 = xyxy[i]
                x1 = float(np.clip((x1 - left) / r, 0, w)); x2 = float(np.clip((x2 - left) / r, 0, w))
                y1 = float(np.clip((y1 - top) / r, 0, h)); y2 = float(np.clip((y2 - top) / r, 0, h))
                cid = int(c[i])
                dets.append(Detection(cid, self.names.get(cid, str(cid)), float(s[i]), x1, y1, x2, y2))
        t3 = time.perf_counter()
        timing = {"preprocess_ms": (t1 - t0) * 1e3, "inference_ms": (t2 - t1) * 1e3,
                  "postprocess_ms": (t3 - t2) * 1e3, "total_ms": (t3 - t0) * 1e3}
        return dets, timing
