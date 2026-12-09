# Navigasi Dokumentasi

Bahasa utama: **Bahasa Indonesia** (`docs/id/`). Ringkasan English di [`docs/en/`](en/README.md) (dokumentasi English lengkap hanya dibuat bila diminta, sesuai standar https://github.com/MENSTRUE/documentation).

## Hierarki sumber kebenaran
1. **Artefak** — `reports/`, `models/` (hash), `runs/`, `evaluation/`.
2. **Kode** — `backend/`, `frontend/`, `notebooks/`.
3. **Dokumentasi** — `README.md` → `docs/id/*` → README komponen.
Jika terjadi konflik, tingkat yang lebih rendah angkanya yang diperbaiki.

## Indeks
| Dokumen | Isi |
|---|---|
| [README root](../README.md) | Pintu masuk, status fitur, hasil, cara jalan |
| [id/dataset_card.md](id/dataset_card.md) | Dataset card lengkap + pemulihan data |
| [id/dataset_provenance.md](id/dataset_provenance.md) | Tabel tautan sumber |
| [id/model_card.md](id/model_card.md) | Model card, checksum, inference contract |
| [id/methodology.md](id/methodology.md) | Alur riset |
| [id/experiments.md](id/experiments.md) | Baseline vs candidate, alasan champion |
| [id/evaluation.md](id/evaluation.md) | Metrik val/test, visual, validitas |
| [id/architecture.md](id/architecture.md) | Arsitektur sistem + kontrak API |
| [id/reproducibility.md](id/reproducibility.md) | Instalasi, Jalur A (inference), Jalur B (training) |
| [id/deployment.md](id/deployment.md) | Konfigurasi, keamanan, kesiapan |
| [id/troubleshooting.md](id/troubleshooting.md) | Galat umum |
| [id/limitations.md](id/limitations.md) | Keterbatasan dan batas klaim |
| [id/recovery_runbook.md](id/recovery_runbook.md) | Pemulihan dan backup |
| [id/quality_gate.md](id/quality_gate.md) | Laporan audit PASS/FAIL/UNKNOWN |
| [registri/REGISTRI_DATASET.csv](registri/REGISTRI_DATASET.csv), [registri/REGISTRI_MODEL.csv](registri/REGISTRI_MODEL.csv) | Registri mesin-terbaca |

## README komponen
[backend](../backend/README.md) · [frontend](../frontend/README.md) · [models](../models/README.md) · [notebooks](../notebooks/README.md) · [reports](../reports/README.md) · [assets](../assets/README.md) · [scripts](../scripts/README.md)
