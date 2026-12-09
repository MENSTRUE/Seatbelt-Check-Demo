# Notebooks

## `seatbelt-check-demo.ipynb`
Pipeline riset lengkap (Kaggle, Tesla T4). SHA-256 berkas `d121a1fe64ad37fa039666b5ee6fd0d7ee01342a4afb73ace1bfc9c3f6313cae` (9,7 MB, berisi output).

| Sel (indeks) | Bagian | Keluaran utama |
|---|---|---|
| 1 | Lingkungan, seed 42, konfigurasi `baseline`/`candidate` | `reports/environment.json` |
| 3 | Penemuan 5 sumber lewat `data.yaml` | `reports/source_registry.json` |
| 5–6 | Audit 27.472 gambar + contoh ontologi | `audit.jsonl`, `image_audit.csv`, `audit_summary.csv`, `class_counts.csv`, `assets/examples/*_ontology.png`, `assets/plots/audit_status.png` |
| 8 | Split beku sumber utama | `frozen_split.csv`, `split_summary.json`, `split_exclusions.csv` |
| 9 | Materialisasi data + remap kelas | `runtime_data.yaml` |
| 11 | Training + seleksi validasi | `validation_results.json`, `champion.json`, `models/champion_best.pt`, `runs/` |
| 13 | Test tertahan + 16 prediksi contoh | `retained_test_metrics.json`, `test_prediction_sample.json`, `assets/examples/test_prediction_*.jpg` |
| 15 | Ekspor + verifikasi ONNX | `models/champion*.onnx`, `onnx_verification.json` |
| 17 | Dokumen otomatis + ZIP (72.909.888 byte) | `artifact_manifest.json` |

## Cara menjalankan ulang (Kaggle)
1. Lampirkan dataset berisi export Roboflow (lihat [dataset card](../docs/id/dataset_card.md#cara-memulihkan-dataset)); aktifkan **GPU T4 dan Internet**.
2. Sesuaikan `ROOT` (sel 1) ke path dataset Anda.
3. Run All. Estimasi dari log: audit ±15 menit, baseline ±23 menit, candidate ±42 menit.
4. Bandingkan dengan nilai referensi di [evaluation.md](../docs/id/evaluation.md).

## Catatan
- Notebook bergantung pada path Kaggle; tidak berjalan lokal tanpa penyesuaian.
- Output tersimpan memuat jalur `/kaggle/...` dan gambar; tinjau privasi sebelum membagikan.
- Metadata Kaggle: `isGpuEnabled: false` walau log memakai Tesla T4 (inkonsistensi metadata).
- Reproduksi di lingkungan bersih **belum diuji**.
