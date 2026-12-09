# Arsitektur

## Diagram sistem
```mermaid
flowchart LR
    subgraph Browser
      UI[React UI: UploadZone, DetectionView, VerdictPlate, Controls, DetectionTable, ModelPanel]
    end
    subgraph Dev[Vite dev/preview server :5173/:4173]
      PX[proxy /api -> VITE_BACKEND_URL]
    end
    subgraph API[FastAPI :8000]
      R1[GET /api/health]
      R2[GET /api/model]
      R3[POST /api/predict]
      SV[services/predictor.py: validasi + verdict + model card]
      INF[inference/yolo_onnx.py: letterbox, ORT, NMS]
    end
    UI --> PX --> API
    R3 --> SV --> INF --> M[(models/champion_best.onnx)]
    R2 --> SV -. baca .-> REP[(reports/*.json)]
```

## Backend (`backend/app`)
| Modul | Tanggung jawab |
|---|---|
| `main.py` | Pabrik aplikasi, CORS (GET/POST; origin dari `CORS_ORIGINS`), muat model di *lifespan*; bila gagal API tetap hidup dan `/api/health` melapor `degraded` |
| `core/config.py` | Pengaturan dari environment (`.env` di root repo bila ada) |
| `inference/yolo_onnx.py` | `YoloOnnxDetector`: hash SHA-256 model, baca `names`/`imgsz` dari metadata ONNX, tolak ekspor `end2end`, cek bentuk output `[1, 4+nc, N]`, letterbox, NMS per kelas, skala ke piksel asli |
| `services/predictor.py` | Validasi unggahan, aturan verdict, kartu model berbasis `reports/` |
| `schemas/prediction.py` | Kontrak Pydantic |
| `api/routes/*` | `health`, `model`, `predict` (semua di prefix `/api`) |

### Kontrak API
| Endpoint | Request | Response sukses |
|---|---|---|
| `GET /api/health` | — | `{status: "ok"|"degraded", model_loaded, detail}` |
| `GET /api/model` | — | `task, architecture, classes{0:seatbelt,1:no_seatbelt}, input_shape, model_file, model_sha256, sha256_matches_report, ultralytics_version, export_date, license_note, validation_metrics, test_metrics, onnx_verification, claim_boundaries[]` |
| `POST /api/predict?conf&iou` | multipart `file` (JPEG/PNG/WebP); `conf` 0,01–0,99 (default 0,25), `iou` 0,05–0,95 (default 0,45) | `verdict, verdict_rule, detections[{class_id,class_name,confidence,box{x1,y1,x2,y2}}], counts, image{width,height,format}, thresholds, timing_ms{preprocess,inference,postprocess,total}, model_sha256, disclaimer` |

Kode galat: `400` kosong/korup, `413` terlalu besar (>8 MB atau >40 MP), `415` tipe/format tidak diizinkan, `422` parameter di luar rentang, `503` model belum dimuat.

### Aturan verdict (turunan)
`no_seatbelt` jika ada deteksi `no_seatbelt` ≥ `conf`; selain itu `seatbelt` jika ada deteksi `seatbelt`; selain itu `inconclusive`. Kebijakan "satu orang tanpa sabuk menandai gambar" adalah keputusan desain, **akurasinya belum diukur**.

## Alur inferensi
1. Baca ≤ 8 MB, cek MIME dan hasil decode (JPEG/PNG/WebP), batas piksel, `verify()`.
2. EXIF-transpose → RGB.
3. Letterbox: skala `r = min(640/h, 640/w)`, pad abu-abu 114, bilinear Pillow.
4. ONNX Runtime CPU → `[1,6,8400]`.
5. Transpos, argmax kelas, buang skor < `conf`, `xyxy`, NMS per kelas (offset kelas) hingga `MAX_DETECTIONS`.
6. Kurangi padding, bagi `r`, clip ke batas gambar.

## Frontend (`frontend/src`)
React 18 + TypeScript + Vite 5; satu stylesheet dengan token terang/gelap.
| Bagian | Peran |
|---|---|
| `pages/InspectPage.tsx` | Tata letak, pengecekan ulang berjeda 350 ms saat slider berubah, ekspor JSON |
| `components/` | `UploadZone`, `DetectionView` (SVG di atas foto, koordinat piksel asli), `VerdictPlate`, `Controls`, `DetectionTable`, `ModelPanel` |
| `hooks/useBackend.ts` | Status API/model; prediksi dengan pembatalan permintaan usang |
| `services/api.ts`, `types/api.ts` | Pembungkus fetch dan tipe yang mencerminkan skema backend |
Proxy dev: `vite.config.ts` meneruskan `/api` ke `VITE_BACKEND_URL` (default `http://127.0.0.1:8000`), sehingga CORS tidak diperlukan saat pengembangan.

## Dependensi
Backend: `fastapi`, `uvicorn[standard]`, `onnxruntime`, `numpy`, `pillow`, `python-multipart`, `pydantic`, `python-dotenv` (+ `pytest`, `httpx`). Diuji 2026-12-09 pada FastAPI 0.166.0, onnxruntime 1.31.0, numpy 2.5.4, Pillow 13.0.0. Frontend: React 18.3.1, Vite 5.4.21, TypeScript 5.6.3 (`package-lock.json`).

## Aliran data dan privasi
Gambar hanya berada di memori proses selama permintaan; tidak ditulis ke disk dan tidak di-log. Tidak ada basis data, sesi, atau autentikasi.
