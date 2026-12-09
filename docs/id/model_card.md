# Model Card — `seatbelt-yolo11n-baseline-v1`

> ID model ini adalah label dokumentasi (bukan ID registri resmi). Fakta bersumber dari `reports/champion.json`, `reports/validation_results.json`, `reports/retained_test_metrics.json`, `reports/onnx_verification.json`, `reports/environment.json`, metadata ONNX, dan notebook. Yang tidak tersedia ditandai **Belum diverifikasi**.

| Bidang | Nilai terverifikasi |
|---|---|
| Tugas | **Deteksi objek** 2 kelas (bukan klasifikasi gambar) |
| Arsitektur | Ultralytics **YOLO11n** (fused: 101 layer, 2.597.294 parameter, 6,4 GFLOPs); inisialisasi bobot pra-latih `yolo11n.pt` |
| Input | Tensor `images` `float32 [1, 3, 640, 640]`, RGB, rentang 0–1 (÷255), NCHW; batch tetap 1 (`dynamic=False`) |
| Preprocessing | Letterbox ke 640×640 dengan padding abu-abu 114; tanpa normalisasi mean/std. Gambar dataset sudah 640×640 (*stretch* oleh Roboflow) |
| Urutan kelas | `0 = seatbelt`, `1 = no_seatbelt` (metadata ONNX `names`; remap dari sumber `1-k` di notebook) |
| Output | `output0 float32 [1, 6, 8400]`: baris 0–3 = `cx, cy, w, h` (piksel 640), baris 4–5 = skor kelas (sudah sigmoid); **tanpa NMS** (`end2end=False`) |
| Threshold | Evaluasi Ultralytics memakai default val; contoh prediksi `conf=0.25`; API default `conf=0.25`, `iou=0.45` (**bukan** hasil tuning; kalibrasi tidak dilakukan) |
| Framework + versi | Ultralytics 8.4.229, torch 2.11.0+cu130, Python 3.13.16 (Kaggle, Tesla T4); ONNX opset 17 (onnx 1.23.2) |
| Dataset + versi | Roboflow *Seat Belt* v1, split beku `61530ddd…eacb4c5` (6.102/285/158) — [dataset card](dataset_card.md) |
| Hiperparameter | `epochs=35` (berhenti dini di epoch 29), `imgsz=640`, `batch=16`, `optimizer=AdamW`, `lr0=0.001`, `patience=10`, `seed=42`, `deterministic=True`, `amp=True`; augmentasi default Ultralytics (mosaic 1,0, fliplr 0,5, hsv) — `runs/baseline/args.yaml` |
| Notebook pelatihan | [`notebooks/seatbelt-check-demo.ipynb`](../../notebooks/seatbelt-check-demo.ipynb); SHA-256 berkas `d121a1fe64ad37fa039666b5ee6fd0d7ee01342a4afb73ace1bfc9c3f6313cae`; commit repo saat audit `15ee927` (commit yang menghasilkan checkpoint: Belum diverifikasi) |
| Lisensi | Kode repo MIT (berkas LICENSE perlu dibenahi); bobot diturunkan dari Ultralytics YOLO11 **AGPL-3.0**; data CC BY 4.0 — **tinjau sebelum distribusi komersial** |

## Checkpoint dan checksum
| Berkas | Format | Ukuran (byte) | SHA-256 | Status | Peran |
|---|---|---|---|---|---|
| `models/champion_best.pt` | PyTorch (Ultralytics) | 5.503.450 | `8429ab79de9fee8c298b5d5327ec85e7dc0fbc5608aa357aafde50e12af1c618` | LOKAL + PUBLIK (di Git, repo GitHub) | Checkpoint champion; cocok dengan `reports/champion.json` |
| `models/champion_best.onnx` | ONNX opset 17 | 10.624.999 | `934d5fdd096a442297cfbeb44fb0fd340f39dd6f4c31fd5321f61c5a3423a4d4` | LOKAL + PUBLIK | **Dipakai API**; cocok dengan `reports/onnx_verification.json` |
| `models/champion.onnx` | ONNX | 10.624.999 | `934d5fdd…a4d4` (identik) | LOKAL + PUBLIK | **Duplikat byte-identik**, tidak dipakai kode; kandidat dihapus (roadmap P3) |

- Sumber unduhan terverifikasi: repository ini sendiri (berkas ada di commit `15ee927`): `https://github.com/MENSTRUE/Seatbelt-Check-Demo/raw/main/models/champion_best.onnx` (dan `.pt`). Release/LFS/Hugging Face: **tidak ada**. Backup kedua: **Belum diverifikasi**.
- Checkpoint `.pt` adalah format pickle PyTorch: muat hanya dari sumber tepercaya.
- Bobot kandidat (`yolo11s`, SHA `99208c4d148fb2d51cace28d28595cf0edcb98889d6dcad49d6dd902fcbc946a`) **tidak disimpan di repo**; hanya hash dan metrik di `reports/validation_results.json`.

## Intended use dan non-goals
**Boleh:** demonstrasi riset/portofolio deteksi sabuk pada foto kabin sejenis data latih; basis eksperimen perbaikan.
**Tidak boleh disimpulkan:** kepatuhan hukum; penegakan/sanksi; kebenaran penggunaan sabuk (hanya "terlihat sabuk"/"tanpa sabuk" menurut anotasi); performa pada kamera, sudut, siang/malam atau negara lain; identifikasi orang. Verdict tingkat gambar di aplikasi adalah **aturan turunan** (tidak ada metrik akurasi tersendiri).

## Training dan evaluasi
Detail: [experiments.md](experiments.md), [evaluation.md](evaluation.md).
| Split | Gambar | Instance | mAP50 | mAP50-95 | mAP75 | Precision | Recall | AP50-95 seatbelt / no_seatbelt |
|---|---|---|---|---|---|---|---|---|
| Validasi (`baseline`, dipakai memilih) | 285 | 332 | 0,8897 | 0,5391 | 0,5918 | 0,9213 | 0,8076 | 0,4441 / 0,6342 |
| Test tertahan (champion) | 158 | 179 | 0,9160 | 0,4896 | 0,4562 | 0,9449 | 0,8608 | 0,4045 / 0,5748 |

Test = *retained source test; unknown prior exposure*: tidak dipakai untuk melatih/memilih di run ini, tetapi sejarah paparan awal sumber tidak diketahui. Evaluasi eksternal: **belum ada**. Precision/recall adalah rata-rata Ultralytics (`mp`, `mr`) pada threshold internal evaluator, bukan titik operasi API.

## Inference contract (API)
`POST /api/predict?conf=0.25&iou=0.45`, multipart `file` → JSON `verdict`, `detections[{class_id,class_name,confidence,box{x1,y1,x2,y2}}]` dalam piksel gambar asli, `counts`, `image`, `timing_ms`, `model_sha256`. Pra-proses persis: EXIF-transpose → RGB → letterbox Pillow (bilinear, pad 114) → ÷255 → ONNX Runtime CPU → argmax kelas → filter `conf` → NMS per kelas (`iou`) → skala balik ke piksel asli. Error: 400/413/415/422/503. Skema: [architecture.md](architecture.md#kontrak-api).

Inference tanpa training ulang (ONNX Runtime, tanpa Ultralytics):
```powershell
Set-Location "D:\porto\100 day\day 52\backend"
.\.venv\Scripts\python.exe -c "import onnxruntime as ort; s=ort.InferenceSession(r'..\models\champion_best.onnx'); print(s.get_inputs()[0].shape, s.get_outputs()[0].shape, s.get_modelmeta().custom_metadata_map['names'])"
# harapan: [1, 3, 640, 640] [1, 6, 8400] {0: 'seatbelt', 1: 'no_seatbelt'}
```

## Known failure modes
- **Domain shift:** satu sumber; kamera/pencahayaan/sudut lain dapat menurun tajam (tidak diukur).
- **Kelas tidak seimbang** (±70–75% `seatbelt`); AP `seatbelt` lebih rendah di test (0,4045) — penyebab belum diselidiki.
- **Confidence tidak terkalibrasi:** skor bukan probabilitas benar; jangan dibaca sebagai akurasi.
- **Kemiripan data lintas split** (kemungkinan bingkai video) dapat membuat metrik terlalu optimis.
- **Batas resolusi/rasio:** training pada gambar 640×640 yang sudah *stretch*; gambar kabin berukuran/rasio lain melewati letterbox dan mungkin berbeda distribusi.
- **Paritas pra-proses** Pillow vs OpenCV pada gambar bukan 640×640: **belum diuji**.
- Paritas ONNX vs PyTorch hanya diuji pada **satu tensor sintetis** (selisih maks 0,0003); bukan paritas penuh.

## Pemulihan checkpoint
1. Cek `models/` lokal → 2. backup kedua (belum ada) → 3. `git checkout 15ee927 -- models/` atau unduh raw GitHub di atas → 4. verifikasi hash:
```powershell
Get-FileHash -LiteralPath .\models\champion_best.pt   -Algorithm SHA256   # 8429ab79...f618
Get-FileHash -LiteralPath .\models\champion_best.onnx -Algorithm SHA256   # 934d5fdd...a4d4
```
5. Uji muat + inference: `pytest` di `backend/` (tes `test_model_info_matches_reports` dan `test_predict_real_image`). Jika model hilang total: Jalur B di [recovery_runbook](recovery_runbook.md).

## Bukti dan status
| Klaim | Bukti | Status |
|---|---|---|
| Champion = baseline YOLO11n | `reports/champion.json` | Terverifikasi |
| Metrik val/test | `reports/validation_results.json`, `reports/retained_test_metrics.json` | Terverifikasi (nilai artefak) |
| SHA ONNX = laporan | `reports/onnx_verification.json` + `Get-FileHash` | Terverifikasi |
| API memuat ONNX + prediksi | 10 tes lulus (2026-12-09); screenshot | Terverifikasi (lokal) |
| Akurasi verdict gambar | — | **Belum dievaluasi** |
| Evaluasi eksternal | — | **Belum ada** |
