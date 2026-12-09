# Backend — Seatbelt Check Demo API

**Status: berjalan dan diuji lokal** (10 tes `pytest` lulus pada 2026-12-09, Linux/Python 3.12, commit `15ee927`; berjalan juga di mesin Windows pengembang menurut screenshot). Layanan FastAPI yang menjalankan ekspor ONNX YOLO11n lewat ONNX Runtime (CPU). Tidak membutuhkan PyTorch/Ultralytics saat runtime.

## Apa yang dilakukan model (dan tidak)
Deteksi dua kelas: `0 = seatbelt`, `1 = no_seatbelt`. API juga mengembalikan **verdict tingkat gambar** (`no_seatbelt` / `seatbelt` / `inconclusive`) berupa **aturan turunan tanpa metrik akurasi tersendiri**. Rincian model: [model card](../docs/id/model_card.md).

## Struktur
```text
backend/
├── app/
│   ├── main.py                  # app factory, CORS, muat model di lifespan
│   ├── core/config.py           # konfigurasi dari environment (.env di root repo)
│   ├── inference/yolo_onnx.py   # letterbox -> ONNX Runtime -> NMS per kelas
│   ├── schemas/prediction.py    # kontrak Pydantic
│   ├── services/predictor.py    # validasi unggahan, verdict, kartu model
│   └── api/{deps.py, routes/{health,model,predict}.py}
├── tests/ (conftest.py, test_api.py, test_inference.py)
└── requirements.txt
```

## Endpoint
| Metode | Path | Fungsi |
|---|---|---|
| GET | `/api/health` | Status API dan pemuatan model (`degraded` bila gagal) |
| GET | `/api/model` | Kelas, bentuk input, SHA-256 + kecocokan dengan `reports/`, metrik val/test, batas klaim |
| POST | `/api/predict?conf=0.25&iou=0.45` | `multipart file` → verdict, deteksi (piksel gambar asli), jumlah, waktu |
Dokumen interaktif: `http://127.0.0.1:8000/docs`. Skema respons lengkap: [architecture.md](../docs/id/architecture.md#kontrak-api).

Galat: `400` kosong/korup · `413` terlalu besar · `415` tipe tidak diizinkan · `422` parameter di luar rentang · `503` model belum dimuat.

## Validasi dan privasi
JPEG/PNG/WebP (MIME **dan** format hasil decode), maks 8 MB dan 40 MP, EXIF-transpose, `verify()`. Gambar hanya di memori; tidak disimpan/di-log.

## Konfigurasi
Variabel opsional di `.env` root repo: `MODEL_PATH`, `REPORTS_DIR`, `MAX_UPLOAD_MB`, `MAX_IMAGE_PIXELS`, `DEFAULT_CONF`, `DEFAULT_IOU`, `MAX_DETECTIONS`, `CORS_ORIGINS`. Tabel nilai bawaan: [deployment.md](../docs/id/deployment.md#konfigurasi-env-di-root-repo-contoh-envexample).

## Setup dan menjalankan (PowerShell)
```powershell
Set-Location "D:\porto\100 day\day 52\backend"
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
Atau menu interaktif: `powershell -ExecutionPolicy Bypass -File ..\scripts\run.ps1`.

## Tes
`test_api.py`: health; kartu model vs `reports/` (SHA, kelas, bentuk); prediksi gambar nyata dengan batas kotak; monotonisitas threshold; gambar kosong; tipe salah; gambar korup; berkas kosong; threshold tak valid. `test_inference.py`: NMS. Tes gambar nyata dilewati (`skip`) bila `assets/examples/test_prediction_*.jpg` tidak ada.

## Troubleshooting
Lihat [troubleshooting.md](../docs/id/troubleshooting.md) (kasus 1–7, 12–13).

## Keterbatasan
- Resize letterbox memakai Pillow; Ultralytics memakai OpenCV. Untuk gambar 640×640 letterbox identik; untuk ukuran lain **paritas belum diuji**.
- CPU saja; tanpa autentikasi/rate limit; verdict belum divalidasi.
