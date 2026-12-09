# Seatbelt Check Demo

> Status: **Prototipe riset yang berjalan lokal** — model, API, dan UI terbukti berjalan (bukti di bagian [Status fitur](#status-fitur)). **Bukan** sistem keselamatan/penegakan yang tersertifikasi. · Diperbarui: 2026-12-09 · Commit audit: `15ee927`

Proyek **Day 52 dari 100 Days of Projects**: demo deteksi **status sabuk pengaman** pada foto kabin kendaraan. Pipeline lengkapnya: audit data → split beku → pelatihan YOLO11 → seleksi di validasi → evaluasi test tertahan → ekspor ONNX terverifikasi → API FastAPI → UI React.

![Screenshot aplikasi berjalan](assets/screenshots/Screenshot%202026-12-09%20093727.png)

*Gambar 1 — Aplikasi berjalan di mesin pengembang (tema gelap). Foto masukannya adalah `assets/examples/test_prediction_*.jpg`, yang sudah memuat kotak biru hasil render notebook; kotak hijau adalah deteksi dari API. Kepercayaan 38,6% di UI dan 0,54 pada gambar notebook berbeda terutama karena masukan adalah gambar hasil render (kotak dan teks tergambar di piksel), bukan foto uji asli; untuk gambar bukan 640×640, resize Pillow juga dapat berbeda dari OpenCV (lihat [limitations](docs/id/limitations.md)).*

## Ringkasan eksekutif
- **Masalah:** kepatuhan sabuk pengaman sulit dipantau dari kamera tertentu (konteks: fleet manager).
- **Pendekatan:** *object detection* dua kelas — `seatbelt` (0) dan `no_seatbelt` (1) — dengan **YOLO11n** (2,6 juta parameter), dilatih hanya pada satu sumber (Roboflow *Seat Belt v1*).
- **Hasil terbukti** (artefak di `reports/`, bukan klaim baru):

| Split | Gambar | mAP50 | mAP50-95 | Precision | Recall |
|---|---|---|---|---|---|
| Validasi (dipakai memilih champion) | 285 | 0,8897 | 0,5391 | 0,9213 | 0,8076 |
| Test tertahan (*retained*, riwayat paparan awal tidak diketahui) | 158 | 0,9160 | 0,4896 | 0,9449 | 0,8608 |

- **Hal yang tidak boleh disimpulkan:** ini deteksi pada data satu sumber; bukan bukti kepatuhan hukum, bukan klasifikasi gambar yang terukur, dan belum ada evaluasi eksternal. Detail: [claim boundaries](#batas-klaim).

## Masalah, pengguna, dan ruang lingkup
| Aspek | Isi |
|---|---|
| Pengguna sasaran | Fleet manager / peneliti yang menilai kelayakan pemantauan sabuk dari foto kabin |
| Tujuan | Proof-of-concept: foto → lokasi dan status sabuk → verdict ringkas |
| Di luar lingkup (non-goals) | Penegakan hukum, identifikasi orang/plat, video real-time, deployment publik, evaluasi di kamera armada nyata |
| Asumsi | Gambar kabin menghadap pengemudi/penumpang depan; domain mirip data latih (Roboflow) |

## Status Before–Now–Next
| Fase | Status dan bukti |
|---|---|
| **Before** | 5 export Roboflow dikumpulkan (27.472 gambar). Hanya 1 sumber dipakai untuk training agar label tidak tercampur. Bukti: [`reports/source_registry.json`](reports/source_registry.json), [`reports/audit_summary.csv`](reports/audit_summary.csv) |
| **Now** | Champion YOLO11n (baseline) terpilih di validasi, dievaluasi pada test tertahan, diekspor ke ONNX; API + UI berjalan. Bukti: [`reports/champion.json`](reports/champion.json), [`reports/retained_test_metrics.json`](reports/retained_test_metrics.json), screenshot di atas, 10 tes backend lulus |
| **Next** | Uji paritas pra-proses di gambar uji bersih, evaluasi eksternal, audit near-duplicate/video, penghapusan berkas ONNX duplikat, tinjauan lisensi AGPL. Lihat [roadmap](#roadmap) |

## Status fitur
| Fitur | Status | Bukti |
|---|---|---|
| Audit 27.472 gambar + label (hash, piksel, geometri YOLO) | **Berjalan (terverifikasi di artefak)** | [`reports/audit_summary.csv`](reports/audit_summary.csv), [`reports/image_audit.csv`](reports/image_audit.csv) |
| Split beku bebas duplikat/keluarga lintas split | **Berjalan** (0 pengecualian) | [`reports/split_summary.json`](reports/split_summary.json), [`reports/frozen_split.csv`](reports/frozen_split.csv) |
| Training baseline vs candidate + seleksi validasi | **Berjalan** | [`reports/validation_results.json`](reports/validation_results.json) |
| Evaluasi test tertahan (champion saja) | **Berjalan**, dengan catatan paparan awal | [`reports/retained_test_metrics.json`](reports/retained_test_metrics.json) |
| Ekspor ONNX + paritas | **Berjalan, cakupan sempit** (1 tensor sintetis, selisih maks 0,0003) | [`reports/onnx_verification.json`](reports/onnx_verification.json) |
| API `/api/health`, `/api/model`, `/api/predict` | **Berjalan + diuji** (10 pytest lulus, 2026-12-09) | [`backend/tests/`](backend/tests/) |
| UI unggah → kotak → verdict → ekspor JSON | **Berjalan** (build lulus; screenshot pengguna) | [`frontend/`](frontend/), Gambar 1 |
| Verdict tingkat gambar (`no_seatbelt`/`seatbelt`/`inconclusive`) | **Aturan turunan, akurasi belum diukur** | [`backend/app/services/predictor.py`](backend/app/services/predictor.py) |
| Paritas pra-proses aplikasi vs Ultralytics pada gambar bersih | **Belum diuji** | — |
| Evaluasi eksternal / kamera armada nyata | **Belum ada** | — |
| Deployment publik, autentikasi | **Direncanakan / tidak ada** | — |
| `scripts/run.ps1` di mesin bersih | **Belum diuji di lingkungan bersih** (dipakai pengembang di Windows) | [`scripts/README.md`](scripts/README.md) |

## Arsitektur
```mermaid
flowchart LR
    U[Pengguna] -->|foto JPEG/PNG/WebP| FE[Frontend React + Vite :5173]
    FE -->|/api/predict proxy| BE[Backend FastAPI :8000]
    BE --> V[Validasi unggahan]
    V --> L[Letterbox 640x640, pad 114]
    L --> ORT[ONNX Runtime CPU: models/champion_best.onnx]
    ORT --> NMS[Decode + NMS per kelas + skala ke piksel asli]
    NMS --> R[Verdict turunan + deteksi + waktu]
    R --> FE
    BE -. baca .-> REP[reports/*.json untuk model card]
```
Detail: [docs/id/architecture.md](docs/id/architecture.md).

## Struktur repository aktual
```text
Seatbelt-Check-Demo/
├── README.md  AGENTS.md  LICENSE  .gitignore  .env.example
├── notebooks/seatbelt-check-demo.ipynb     # pipeline riset (Kaggle, T4)
├── models/ champion_best.pt  champion_best.onnx  champion.onnx(duplikat)  README.md
├── reports/                                # artefak bukti (JSON/CSV/YAML) + README.md
├── runs/ (baseline, candidate: results.csv, args.yaml, kurva; tanpa bobot)  evaluation/ (baseline_val, candidate_val, champion_test)
├── assets/ plots/ examples/ screenshots/ diagrams/ README.md
├── backend/  app/ (api, core, inference, schemas, services)  tests/  requirements.txt
├── frontend/ src/ (components, pages, hooks, services, types, styles)  package.json
├── docs/ README.md  id/ (utama)  en/ (ringkasan)  registri/ (CSV registri)
└── scripts/ run.ps1  README.md
```

## Dataset dan provenance (ringkas)
Lima export Roboflow Universe, semuanya tercatat **CC BY 4.0** pada metadata export. **Hanya satu yang dilatih**: *Seat Belt v1* (`seat-belt-3qghu`). Tabel tautan, versi, dan cara memperoleh ulang ada di [dataset card](docs/id/dataset_card.md) dan [registri CSV](docs/registri/REGISTRI_DATASET.csv).

| # | Dataset | Versi | Digunakan | Tautan sumber |
|---|---|---|---|---|
| 1 | Seat Belt | v1 | **Ya (training/val/test)** | https://universe.roboflow.com/grad-proj-n8q6d/seat-belt-3qghu/dataset/1 |
| 2 | Seat-Belt Detection | v5 | Tidak (audit saja) | https://universe.roboflow.com/2tech/seat-belt-detection-udcfg/dataset/5 |
| 3 | SeatBelt Detection | v2 | Tidak | https://universe.roboflow.com/shivam-kumar-tl6qm/seatbelt-detection-fimwe/dataset/2 |
| 4 | Seatbelt Detection | v4 | Tidak | https://universe.roboflow.com/seatbelttraining-7yh0f/seatbelt-detection-lb1ec/dataset/4 |
| 5 | Seatbelt and Mobile | v1 | Tidak | https://universe.roboflow.com/skrpis/seatbelt_and_mobile_detection-1qojv-682lh/dataset/1 |

Data mentah **tidak** ada di repo ini (lihat [lisensi dan redistribusi](docs/id/dataset_card.md#batasan-dan-lisensi)).

## Model dan evaluasi
- Model: YOLO11n, input `1×3×640×640`, output `1×6×8400`. Kartu lengkap: [docs/id/model_card.md](docs/id/model_card.md).
- Seleksi champion: `baseline` (YOLO11n) vs `candidate` (YOLO11s) → baseline menang pada mAP50-95 validasi (0,5391 vs 0,5274). Logika dan batasannya: [experiments.md](docs/id/experiments.md).
- Evaluasi, per-kelas, dan interpretasi: [evaluation.md](docs/id/evaluation.md).

![Matriks konfusi test](assets/plots/test_confusion_matrix.png)

*Gambar 2 — Matriks konfusi detektor pada test tertahan (158 gambar), keluaran Ultralytics. Ini evaluasi **deteksi**, bukan klasifikasi gambar.*

![Kurva PR test](assets/plots/test_BoxPR_curve.png)

*Gambar 3 — Kurva Precision–Recall per kelas pada test tertahan. Perhatikan kelas `no_seatbelt` (lebih jarang: 44 instance vs 135) memiliki AP50-95 lebih tinggi (0,5748) daripada `seatbelt` (0,4045) pada split ini.*

![Contoh prediksi test](assets/examples/test_prediction_00.jpg)

*Gambar 4 — Salah satu dari 16 contoh prediksi acak (seed 42, bukan dipilih dari yang terbaik). Dapat memuat wajah orang; tinjau privasi sebelum dipublikasikan.*

## Instalasi dan menjalankan (Windows PowerShell)
Prasyarat: Python 3.10+, Node.js 18+, Git. Jalur cepat interaktif:
```powershell
Set-Location "D:\porto\100 day\day 52"
powershell -ExecutionPolicy Bypass -File .\scripts\run.ps1
```
Atau manual — panduan lengkap: [docs/id/reproducibility.md](docs/id/reproducibility.md) dan [deployment.md](docs/id/deployment.md).

## Pemulihan tanpa training ulang (Jalur A, ringkas)
1. `git clone https://github.com/MENSTRUE/Seatbelt-Check-Demo.git` (checkpoint ada langsung di Git, 5,3 MB `.pt` + 10,6 MB `.onnx`).
2. Verifikasi checksum (nilai di [model card](docs/id/model_card.md#checkpoint-dan-checksum)):
```powershell
Get-FileHash -LiteralPath .\models\champion_best.onnx -Algorithm SHA256
# harus 934d5fdd096a442297cfbeb44fb0fd340f39dd6f4c31fd5321f61c5a3423a4d4
```
3. Jalankan tes backend dan aplikasi. Runbook penuh: [recovery_runbook.md](docs/id/recovery_runbook.md).

## Reproducibility training (Jalur B, ringkas)
Notebook [`notebooks/seatbelt-check-demo.ipynb`](notebooks/seatbelt-check-demo.ipynb) (Kaggle, Tesla T4, Python 3.13.16, torch 2.11.0+cu130, Ultralytics 8.4.229, seed 42, `deterministic=True`). Data dibaca dari dataset Kaggle `loliwibu/day-52-dataset`. **Reproduksi di lingkungan bersih belum diuji**; toleransi hasil belum ditetapkan. Lihat [reproducibility.md](docs/id/reproducibility.md).

## Keamanan, privasi, dan lisensi
- Unggahan divalidasi (MIME + format hasil decode, ≤ 8 MB, ≤ 40 MP), diproses di memori, tidak disimpan. Tidak ada autentikasi — **jangan diekspos ke internet** tanpa lapisan keamanan ([deployment.md](docs/id/deployment.md)).
- Kode repo: MIT, tetapi berkas `LICENSE` masih memuat placeholder `[YOUR NAME]` (**perlu diperbaiki**). Bobot model diturunkan dari **Ultralytics YOLO11 (AGPL-3.0)** → tinjau implikasi lisensi sebelum distribusi/komersial. Data: CC BY 4.0 (wajib atribusi, lihat dataset card).

## Keterbatasan utama
Satu sumber data; riwayat test asli tidak diketahui (bukan buta murni); nama berkas bertanda waktu mengindikasikan kemungkinan bingkai video berdekatan lintas split (belum diverifikasi); audit near-duplicate hanya dHash identik; verdict gambar belum divalidasi; tidak ada evaluasi eksternal. Lengkap: [limitations.md](docs/id/limitations.md).

## Batas klaim
| Boleh | Tidak boleh |
|---|---|
| "Detektor YOLO11n mencapai mAP50 0,916 pada test tertahan 158 gambar dari sumber yang sama" | "Akurasi sistem 91,6%" atau "terbukti mendeteksi pelanggaran" |
| "Aplikasi menampilkan kotak dan verdict turunan" | "Verdict gambar sudah divalidasi" |
| "Prototipe riset" | "Siap produksi", "sesuai regulasi" |

## Roadmap
| Prioritas | Pekerjaan | Kriteria selesai (dapat diverifikasi) |
|---|---|---|
| P1 | Perbaiki `LICENSE` (nama pemegang hak cipta) | Tidak ada `[YOUR NAME]` di berkas |
| P1 | Uji paritas pra-proses app vs Ultralytics pada ≥100 gambar test bersih | Laporan selisih confidence/box di `reports/` |
| P1 | Uji `run.ps1` + instalasi di Windows bersih | Item QUALITY_GATE "command dicoba" → PASS |
| P2 | Audit near-duplicate/video (mis. embedding atau urutan timestamp) | Laporan jumlah pasangan lintas split |
| P2 | Evaluasi eksternal pada sumber lain (mis. salah satu dari 4 dataset tak terpakai, dengan pemetaan label eksplisit) | Metrik terpisah di `reports/` |
| P3 | Hapus `models/champion.onnx` (duplikat byte-identik) setelah memeriksa referensi | Tidak ada tautan rusak; `git diff` ditinjau |
| P3 | Backup kedua dataset + model di luar mesin kerja | Lokasi dan hasil uji pulih tercatat di registri |

## FAQ singkat
- **Kenapa `models/champion.onnx` dan `champion_best.onnx` ada dua?** Keduanya byte-identik (SHA-256 sama); API memakai `champion_best.onnx`.
- **Kenapa tidak klasifikasi CNN seperti di brief?** Dataset berupa anotasi kotak, sehingga yang dilatih adalah detektor; verdict gambar diturunkan dari deteksi.
- **Apakah angka test bisa dipercaya sebagai buta?** Tidak sepenuhnya; lihat [evaluation.md](docs/id/evaluation.md#catatan-validitas-test).

## Peta dokumentasi
[Indeks](docs/README.md) · [Dataset card](docs/id/dataset_card.md) · [Provenance](docs/id/dataset_provenance.md) · [Model card](docs/id/model_card.md) · [Metodologi](docs/id/methodology.md) · [Eksperimen](docs/id/experiments.md) · [Evaluasi](docs/id/evaluation.md) · [Arsitektur](docs/id/architecture.md) · [Reproducibility](docs/id/reproducibility.md) · [Deployment](docs/id/deployment.md) · [Troubleshooting](docs/id/troubleshooting.md) · [Limitasi](docs/id/limitations.md) · [Runbook pemulihan](docs/id/recovery_runbook.md) · [Quality gate](docs/id/quality_gate.md) · [English summary](docs/en/README.md)

## Referensi
- Ultralytics YOLO docs: https://docs.ultralytics.com
- Roboflow Universe (sumber dataset): https://universe.roboflow.com
- Standar dokumentasi yang dipakai: https://github.com/MENSTRUE/documentation
