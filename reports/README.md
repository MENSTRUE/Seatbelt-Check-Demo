# Reports

Bukti penelitian yang dihasilkan notebook (dibaca juga oleh backend untuk `/api/model`). **Jangan menggabungkan metrik split/model berbeda dan jangan mengedit manual.**

| Berkas | Isi | Dipakai oleh |
|---|---|---|
| `source_registry.json` | 5 sumber: URL, versi, lisensi, kelas, jumlah, README Roboflow | dataset card |
| `input_package_manifest.json` | 4 arsip ZIP asli + SHA-256 + path asal | dataset card (checksum) |
| `input_flatten_audit.json` | 54.964 berkas data, 5 arsip bersarang, `data.yaml` duplikat | dataset card |
| `audit.jsonl`, `image_audit.csv` | Audit per gambar (hash, piksel, dHash, status) | audit |
| `audit_summary.csv`, `class_counts.csv` | Ringkasan status dan jumlah kotak | dataset card |
| `frozen_split.csv`, `split_summary.json`, `split_exclusions.csv` | Manifest split beku, `split_sha256`, pengecualian (kosong) | evaluation |
| `runtime_data.yaml` | `data.yaml` saat training (kelas `seatbelt`,`no_seatbelt`) | model card |
| `validation_results.json`, `champion.json` | Metrik validasi baseline/candidate dan champion | backend `/api/model` |
| `retained_test_metrics.json` | Metrik test tertahan (protokol dicantumkan) | backend `/api/model` |
| `onnx_verification.json` | Paritas ONNX (1 tensor sintetis) + SHA-256 | backend `/api/model` |
| `test_prediction_sample.json` | 16 prediksi contoh (seed 42) | assets |
| `environment.json` | Versi Python/torch/Ultralytics, seed, GPU | reproducibility |
| `artifact_manifest.json` | Daftar 178 berkas bundel + SHA-256 (disusun di Kaggle; tidak mencakup berkas aplikasi) | recovery |
| `training_runs/{baseline,candidate}/` | `results.csv`, `args.yaml`, kurva | experiments |

Catatan: `artifact_manifest.json` menggambarkan ZIP riset dari Kaggle, bukan seluruh repo saat ini. Bukti validitas lainnya: lihat [quality_gate](../docs/id/quality_gate.md).
