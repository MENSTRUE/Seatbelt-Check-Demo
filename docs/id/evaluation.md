# Evaluasi

Seluruh angka disalin dari artefak: `reports/validation_results.json` (validasi), `reports/retained_test_metrics.json` (test), `reports/test_prediction_sample.json` (contoh). Jangan menggabungkan angka kedua split.

## Split dan prosedur
| Split | Gambar | Instance | Fungsi |
|---|---|---|---|
| train | 6.102 | seatbelt 5.333 / no_seatbelt 2.339 | melatih |
| val | 285 | 332 (266 / 66) | memilih champion |
| test (tertahan) | 158 | 179 (135 / 44) | evaluasi akhir champion, sekali |

Metrik adalah **metrik deteksi** (box mAP, IoU 0,5–0,95), bukan akurasi per gambar.

## Metrik validasi vs test (champion `baseline`)
| Metrik | Validasi | Test tertahan | Selisih (test − val) |
|---|---|---|---|
| mAP50 | 0,8897 | 0,9160 | +0,0263 |
| mAP50-95 | 0,5391 | 0,4896 | −0,0495 |
| mAP75 | 0,5918 | 0,4562 | −0,1356 |
| Precision (mean) | 0,9213 | 0,9449 | +0,0236 |
| Recall (mean) | 0,8076 | 0,8608 | +0,0532 |

## Per kelas (AP50-95)
| Kelas | Validasi | Test |
|---|---|---|
| `seatbelt` (0) | 0,4441 | 0,4045 |
| `no_seatbelt` (1) | 0,6342 | 0,5748 |

AP per-kelas pada IoU 0,5 tidak tersimpan di artefak: **Belum dievaluasi / tidak tersedia**.

## Visual
![Matriks konfusi test](../../assets/plots/test_confusion_matrix.png)

*Gambar 1 — Matriks konfusi deteksi (test, 158 gambar). Baris/kolom termasuk "background" (deteksi tanpa objek / objek tak terdeteksi).*

![Matriks konfusi ternormalisasi test](../../assets/plots/test_confusion_matrix_normalized.png)

*Gambar 2 — Versi ternormalisasi: proporsi per kelas sebenarnya.*

![Kurva PR test](../../assets/plots/test_BoxPR_curve.png)

*Gambar 3 — Kurva PR per kelas; luas di bawah kurva berkaitan dengan AP50.*

![Kurva F1 test](../../assets/plots/test_BoxF1_curve.png)

*Gambar 4 — F1 vs confidence; berguna untuk memilih threshold operasi, tetapi pemilihan dari test akan menjadikannya tidak buta (jangan dilakukan).*

![Prediksi test batch 0](../../assets/plots/test_val_batch0_pred.jpg)

*Gambar 5 — Prediksi pada satu batch test (keluaran Ultralytics). Bandingkan dengan label sebenarnya:*

![Label test batch 0](../../assets/plots/test_val_batch0_labels.jpg)

*Gambar 6 — Label sebenarnya batch yang sama.*

## Interpretasi
- mAP50 test (0,916) lebih tinggi dari validasi, tetapi mAP50-95 dan mAP75 **lebih rendah**: lokalisasi presisi (IoU tinggi) lebih sulit; deteksi kasar sudah baik. Pada test 158 gambar, selisih ±0,03–0,05 dapat disebabkan variasi sampel, bukan perbaikan/penurunan nyata.
- `no_seatbelt` memiliki AP50-95 lebih tinggi meski jumlahnya lebih sedikit; penyebab (ukuran kotak, konteks, anotasi) **belum diselidiki**.
- Gambar-gambar contoh (`assets/examples/test_prediction_*.jpg`, 16 gambar seed 42) belum dianalisis kesalahan secara sistematis; **error analysis kuantitatif belum dilakukan**.

## Catatan validitas test
Test ini *held out* dari run ini (tidak dipakai melatih/memilih) tetapi berstatus **"retained source test; unknown prior exposure"**: split berasal dari Roboflow dan riwayat paparan sebelumnya tidak diketahui. Ditambah risiko kemiripan lintas split (kemungkinan bingkai video; lihat [limitations](limitations.md)), angka test **bukan** estimasi generalisasi yang bersih. Evaluasi eksternal belum ada.

## Verifikasi runtime aplikasi
| Pemeriksaan | Hasil | Bukti |
|---|---|---|
| Paritas ONNX vs PyTorch | selisih maks 0,0003 (satu tensor sintetis) | `reports/onnx_verification.json` |
| Model memuat dan prediksi via API | 10/10 tes lulus (Linux, Python 3.12, 2026-12-09) | `backend/tests/` |
| Aplikasi berjalan di mesin pengembang (Windows) | Terlihat pada screenshot (latensi 289 ms) | `assets/screenshots/` |
| Paritas aplikasi vs Ultralytics pada foto uji bersih | **Belum diuji** | — |
| Akurasi verdict tingkat gambar | **Belum dievaluasi** | — |
