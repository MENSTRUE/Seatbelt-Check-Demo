# Limitations and claim boundaries

Research prototype. Known limitations (details in the [Indonesian version](../id/limitations.md)):

- **Detection, not classification.** The image-level verdict (`no_seatbelt` / `seatbelt` / `inconclusive`) is a derived rule with no measured accuracy.
- **Single training source**; no external evaluation; the test split has *unknown prior exposure*.
- **Possible near-duplicate / video-frame leakage** across splits (timestamp-like filenames); the audit covers only exact hashes, pixels, filename families and identical dHash. Unverified.
- Class imbalance (~70–75% `seatbelt`); only 44 `no_seatbelt` test instances.
- ONNX parity checked on **one synthetic tensor** only; preprocessing parity of the app (Pillow) vs Ultralytics (OpenCV) is **not tested** on clean photos.
- No authentication, rate limiting or TLS; local use only. No automated UI tests. `scripts/run.ps1` not tested on a clean machine.
- Licensing review pending: weights derived from Ultralytics YOLO11 (AGPL-3.0); data CC BY 4.0; the `LICENSE` file still contains a `[YOUR NAME]` placeholder.
- Training has not been reproduced in a clean environment; checkpoint hashes are not expected to be identical across runs.
