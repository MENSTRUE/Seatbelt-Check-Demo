# English summary

The primary documentation is in **Indonesian** ([`docs/id/`](../id/README.md)). This page summarizes the project for English readers; full English documentation is produced only on request.

**Seatbelt Check Demo (Day 52 / 100 Days of Projects)** is a research prototype that detects seatbelt status in vehicle-cabin photos. It trains a YOLO11n **object detector** (classes `0 = seatbelt`, `1 = no_seatbelt`) on one Roboflow export (*Seat Belt v1*), exports it to ONNX, and serves it through a FastAPI backend and a React UI.

| Item | Value (source) |
|---|---|
| Training data | Seat Belt v1: 6,102 train / 285 val / 158 test images after audit (`reports/split_summary.json`) |
| Champion | YOLO11n baseline, selected on validation mAP50-95 (`reports/champion.json`) |
| Validation | mAP50 0.8897, mAP50-95 0.5391, P 0.9213, R 0.8076 |
| Retained test | mAP50 0.9160, mAP50-95 0.4896, P 0.9449, R 0.8608 — *unknown prior exposure of the source test split* |
| ONNX SHA-256 | `934d5fdd096a442297cfbeb44fb0fd340f39dd6f4c31fd5321f61c5a3423a4d4` |
| Tests | Backend: 10 pytest tests passed (2026-12-09); frontend build passed; no automated UI tests |
| Not done | External evaluation, accuracy of the derived image-level verdict, clean-machine reproduction of training, production deployment |

Start here: [dataset_provenance.md](dataset_provenance.md) · [limitations.md](limitations.md) · Indonesian [model card](../id/model_card.md) and [recovery runbook](../id/recovery_runbook.md).
