# Quality Gate — Laporan Audit Dokumentasi

Tanggal audit: **2026-12-09** · Repo: `https://github.com/MENSTRUE/Seatbelt-Check-Demo.git` · Branch `main` · Commit diaudit `15ee927` ("front end beck end") · Standar: https://github.com/MENSTRUE/documentation (`prompts/MASTER_PROMPT_DOKUMENTASI.md`, `checklists/QUALITY_GATE.md`).
`UNKNOWN` tidak dianggap PASS. Auditor tidak mengubah kode, model, data, atau notebook.

## Matriks klaim
| Klaim | Bukti (artefak/berkas) | Status | Risiko |
|---|---|---|---|
| 5 sumber, 27.472 gambar, 27.457 ok/14 empty/1 quarantine | `reports/audit_summary.csv`, output notebook sel 5 | Terverifikasi | Rendah |
| Hanya `seat-belt-3qghu` dilatih | `PRIMARY` di notebook sel 1; `split_summary.json` | Terverifikasi | Rendah |
| Split 6.102/285/158, 0 pengecualian | `reports/split_summary.json`, `frozen_split.csv` | Terverifikasi | Near-duplicate/video tak teruji |
| Champion = baseline YOLO11n | `reports/champion.json` | Terverifikasi | Selisih kecil |
| mAP validasi/test (tabel README) | `validation_results.json`, `retained_test_metrics.json` | Terverifikasi (disalin) | Test tidak buta penuh |
| SHA-256 `.pt`/`.onnx` | `reports/champion.json`, `onnx_verification.json`, `artifact_manifest.json`, `Get-FileHash`/`sha256sum` saat audit | Terverifikasi | Rendah |
| ONNX paritas | `onnx_verification.json` (1 tensor sintetis, 0,0003) | Terverifikasi, cakupan sempit | Sedang |
| API memuat model + 10 tes | `pytest` 10 passed (2026-12-09, Linux/Python 3.12, commit 15ee927) | Terverifikasi (lokal) | Windows tidak diuji otomatis |
| Frontend build | `npm ci && npm run build` sukses (2026-12-09) | Terverifikasi | Tanpa tes UI |
| Aplikasi berjalan di Windows | `assets/screenshots/Screenshot 2026-12-09 093727.png` | Terverifikasi (bukti visual) | Versi Python/Node tak tercatat |
| Verdict tingkat gambar akurat | — | **Belum dievaluasi** | Tinggi bila diklaim |
| Paritas pra-proses app vs Ultralytics | — | **Belum diuji** | Sedang |
| Evaluasi eksternal | — | **Belum ada** | Tinggi bila diklaim |
| Kebocoran near-duplicate/video | Nama berkas cap-waktu (indikasi) | **Belum diverifikasi** | Sedang–tinggi |
| `run.ps1` di mesin bersih | — | **Belum diuji** | Sedang |
| Lisensi AGPL/CC BY ditinjau | — | **Belum dilakukan** | Sedang |

## Checklist
| Pemeriksaan | Status | Bukti |
|---|---|---|
| Repo, branch, commit teridentifikasi | PASS | `main` @ `15ee927`; `git log` |
| README sesuai implementasi | PASS | Matriks klaim; README ditulis ulang dari artefak |
| Semua command instalasi telah dicoba | UNKNOWN | Linux: pytest + build dicoba; Windows: dipakai pengembang (screenshot) tetapi tidak dicoba ulang di mesin bersih; command PowerShell di docs **tidak dijalankan** oleh auditor |
| API/UI memiliki smoke test | PASS (API) / FAIL (UI otomatis) | `backend/tests/`; tidak ada tes UI |
| Dataset provenance asli, versi, lisensi tercatat | PASS | `docs/id/dataset_card.md`, `reports/source_registry.json`; ketersediaan URL belum dicek |
| Dataset tersedia lokal dan di backup kedua | UNKNOWN | Path lokal tercatat di manifest; backup kedua tidak tercatat |
| Cleaning, duplicate/leakage, split terdokumentasi | PASS (dengan batas) | `dataset_card.md`, `methodology.md`; batas di `limitations.md` |
| Checkpoint ditemukan / URL terverifikasi | PASS | `models/` di Git; URL raw GitHub dari berkas yang ada |
| Checkpoint SHA-256 + class mapping + preprocessing benar | PASS | `model_card.md`; metadata ONNX `names`; tes `test_model_info_matches_reports` |
| Inference dari checkpoint pulih terbukti | PASS | 10 tes lulus memuat `champion_best.onnx` dari clone |
| Validasi, test, evaluasi eksternal terpisah | PASS (val/test) / FAIL (eksternal belum ada) | `evaluation.md` |
| Batasan risiko dan domain shift tertulis | PASS | `limitations.md` |
| Secret / data privat tidak bocor | UNKNOWN | Pemindaian pola (api key, token, password, `ghp_`, `rf_`) pada file teks repo dan notebook: 0 temuan; gambar contoh memuat orang/plat (tinjau hak/privasi) |
| Tautan internal dan visual valid | PASS | Pemeriksaan skrip otomatis atas semua `.md` (lihat ringkasan pemeriksaan pada hasil akhir) |
| Git diff ditinjau sebelum publikasi | UNKNOWN | Menunggu tinjauan pengguna (perintah `git add` bertahap diberikan) |

## Temuan non-dokumen (tidak diubah oleh auditor)
| # | Temuan | Saran |
|---|---|---|
| 1 | `LICENSE` memuat `Copyright (c) 2026 [YOUR NAME]` | Ganti dengan nama pemegang hak cipta |
| 2 | `models/champion.onnx` duplikat byte-identik dengan `champion_best.onnx` | Hapus setelah `git grep champion.onnx` memastikan tak ada referensi |
| 3 | `.env.example` memuat `APP_*`, `FRONTEND_PORT`, `MODEL_DEVICE` yang tidak dibaca kode | Hapus atau implementasikan |
| 4 | Nama screenshot berspasi (`Screenshot 2026-12-09 093727.png`) | Opsional: ganti nama menjadi `application.png` dan perbarui tautan README |
| 5 | Metadata Kaggle notebook: `isGpuEnabled: false` padahal log memakai Tesla T4 | Catat sebagai inkonsistensi metadata; tidak memengaruhi hasil |
| 6 | `backend/AGENTS.md`/`frontend/AGENTS.md` tidak diubah (masih berbahasa Inggris dan konsisten dengan root) | Opsional: terjemahkan |

## Status rilis
- **Documentation ready:** YA — klaim penting berbukti; tidak ada FAIL kritis; batas dicantumkan.
- **Recoverable:** SEBAGIAN — Jalur A (inference) dapat dipulihkan dari Git; dataset: arsip lokal + Kaggle belum terverifikasi backup kedua.
- **Reproducible:** **BELUM** — training ulang belum diuji eksplisit di lingkungan bersih.
