# Eksperimen

Sumber: `reports/validation_results.json`, `reports/champion.json`, `reports/training_runs/{baseline,candidate}/results.csv` dan `args.yaml`, `evaluation/*_val`, notebook bagian 4.

## Konfigurasi
| Nama | Model | Epoch maks / berjalan | Batch | lr0 | Epoch terbaik* | Checkpoint SHA-256 |
|---|---|---|---|---|---|---|
| baseline | YOLO11n (2,6 jt param) | 35 / 29 | 16 | 0,001 | 19 | `8429ab79de9fee8c298b5d5327ec85e7dc0fbc5608aa357aafde50e12af1c618` |
| candidate | YOLO11s | 45 / 31 | 12 | 0,0007 | 21 | `99208c4d148fb2d51cace28d28595cf0edcb98889d6dcad49d6dd902fcbc946a` |

*menurut mAP50-95 per epoch di `results.csv` (baseline 0,5378; candidate 0,5276). Nilai itu dihitung selama training dan sedikit berbeda dari evaluasi ulang `best.pt` di bawah (batch/protokol berbeda).

## Perbandingan di validasi (285 gambar, 332 instance)
| Konfigurasi | mAP50 | mAP50-95 | mAP75 | Precision | Recall | AP50-95 seatbelt | AP50-95 no_seatbelt |
|---|---|---|---|---|---|---|---|
| **baseline** | **0,8897** | **0,5391** | 0,5918 | 0,9213 | 0,8076 | 0,4441 | 0,6342 |
| candidate | 0,8732 | 0,5274 | **0,6040** | **0,9393** | **0,8125** | 0,4319 | 0,6230 |

## Alasan memilih champion
Aturan yang ditetapkan sebelum melihat test: **mAP50-95 validasi tertinggi** → `baseline`. Selisih 0,0117 mAP50-95 sangat kecil pada validasi 285 gambar dan satu seed; kedua konfigurasi tidak dapat dibedakan secara statistik. Candidate unggul pada mAP75, precision, recall (selisih kecil) — aturan seleksi tidak memakai metrik itu. Keuntungan praktis baseline: model lebih kecil (5,5 MB `.pt`) dan latih ±1,8× lebih cepat. Candidate **tidak dievaluasi di test** dan bobotnya tidak disimpan di repo.

## Kurva pelatihan
![Kurva training baseline](../../assets/plots/baseline_results.png)

*Gambar 1 — Loss dan metrik per epoch, run baseline (keluaran Ultralytics).*

![Kurva training candidate](../../assets/plots/candidate_results.png)

*Gambar 2 — Run candidate. Kedua run berhenti dini (patience 10), sehingga bukan sampai batas epoch.*

## Catatan
- Tidak ada baseline non-deep-learning atau model sumber ganda; perbandingan hanya dua ukuran YOLO11.
- Tidak ada pencarian hiperparameter; satu seed.
- Perbandingan baseline/candidate bukan ablation terkontrol (beberapa faktor berubah bersamaan).
