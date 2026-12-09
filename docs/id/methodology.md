# Metodologi

Seluruh langkah berikut dieksekusi di notebook [`seatbelt-check-demo.ipynb`](../../notebooks/seatbelt-check-demo.ipynb) (Kaggle, Tesla T4). Angka bersumber dari output notebook dan `reports/`.

## Alur penelitian
```mermaid
flowchart TD
    A[5 export Roboflow YOLOv8] --> B[Penemuan sumber via data.yaml]
    B --> C[Audit tiap gambar: SHA-256, piksel, EXIF, geometri YOLO, keluarga nama, dHash]
    C --> D[Pilih 1 sumber utama: seat-belt-3qghu]
    D --> E[Grup terhubung + split beku train/val/test]
    E --> F[Materialisasi ke /kaggle/temp + remap kelas 1-k]
    F --> G[Latih baseline YOLO11n dan candidate YOLO11s]
    G --> H[Pilih champion di VALIDASI mAP50-95]
    H --> I[Evaluasi test tertahan: champion saja]
    I --> J[Ekspor ONNX + paritas satu tensor]
    J --> K[Artefak + ZIP 72,9 MB]
```

## 1. Lingkungan dan seed
`SEED=42` untuk `random`, `numpy`, `torch`; Ultralytics `seed=42`, `deterministic=True`. Lingkungan terekam di `reports/environment.json`: Python 3.13.16, torch 2.11.0+cu130, Ultralytics 8.4.229, Tesla T4. Catatan: metadata notebook menandai `isGpuEnabled: false` sementara log memakai CUDA:0 — inkonsistensi metadata Kaggle yang tidak mempengaruhi hasil tetapi **belum dijelaskan**.

## 2. Penemuan dan audit
Detail pada [dataset_card.md](dataset_card.md). Poin metodologis: pekerjaan paralel terbatas (`WORKERS=8`), hash berkas dan hash piksel (decode penuh), dHash 9×8 sebagai **diagnostik** (bukan verifikasi kemiripan menyeluruh), label kosong/geometri buruk dikarantina.

## 3. Validasi anotasi
Aturan geometri YOLO: 5 kolom, kelas dalam rentang, nilai berhingga, `w,h > 0`, kotak dalam [0,1] (toleransi 1e-5). Inspeksi visual: 12 sampel acak per sumber (seed 42) dirender ke `assets/examples/*_ontology.png` sebagai **anotasi sumber, bukan prediksi**. Tidak ada verifikasi manual semantik per kotak.

## 4. Pembersihan dan pra-proses
- Pengeluaran: label kosong (14), karantina (1).
- Remap label sumber utama `{0:NoSeatBelt,1:SeatBelt}` → `{0:seatbelt,1:no_seatbelt}`; kotak di-clip ke gambar.
- Penyalinan ke scratch dengan **verifikasi hash** setelah salin; Kaggle input tidak ditulis.
- Pra-proses saat training: letterbox/resize Ultralytics 640; augmentasi online default Ultralytics (mosaic, flip, HSV, dll.).

## 5. Duplikat dan kebocoran
Grup terhubung (union-find) atas tiga kunci: SHA-256 berkas, SHA-256 piksel, keluarga nama (`*.rf.<hash>` dibuang). Aturan: grup lintas split hanya dipertahankan di partisi prioritas tertinggi (test > val > train); duplikat piksel dengan anotasi bertentangan dibuang; assertion memastikan tidak ada kunci yang muncul di >1 split. Hasil: 0 pengecualian, 0 grup dHash identik lintas split. **Tidak mencakup** kemiripan hampir-sama (near-duplicate) atau bingkai video — lihat [limitations](limitations.md).

## 6. Split
Split asli Roboflow dipertahankan (bukan pengacakan baru): train 6.102 / val 285 / test 158, `split_sha256 = 61530ddd…eacb4c5`. Tidak ada split berbasis grup/waktu/spasial selain gabungan keluarga/hash di atas.

## 7. Model dan pelatihan
Dua konfigurasi dengan data dan protokol validasi sama (640 px) — **bukan ablation terkontrol** karena kapasitas, epoch, batch, dan learning rate berbeda sekaligus.
| Konfigurasi | Bobot awal | Epoch (maks) | Epoch berjalan | Batch | lr0 | Waktu latih |
|---|---|---|---|---|---|---|
| `baseline` | `yolo11n.pt` | 35 | 29 (early stopping; terbaik epoch 19) | 16 | 0,001 | ±1.406 dtk |
| `candidate` | `yolo11s.pt` | 45 | 31 (early stopping; terbaik epoch 21) | 12 | 0,0007 | ±2.503 dtk |
Optimizer AdamW, `patience=10`, AMP aktif. Sumber waktu/epoch: `reports/training_runs/*/results.csv` (kolom `epoch`, `time`).

## 8. Seleksi dan evaluasi akhir
Champion = mAP50-95 validasi tertinggi (`max(results, key=map50_95)`). Test dievaluasi **hanya** untuk champion. Contoh prediksi: 16 gambar uji acak (seed 42) pada `conf=0.25`, tidak dipilih dari yang terbaik.

## 9. Ekspor
`model.export(format='onnx', imgsz=640, dynamic=False, simplify=False, opset=17)`; verifikasi dengan ONNX Runtime CPU vs PyTorch pada satu tensor acak (seed 42): bentuk sama `[1,6,8400]`, semua berhingga, `allclose(rtol=1e-3, atol=1e-2)`, selisih maks 0,0003. Cakupan: **bukan paritas penuh**.

## 10. Keterbatasan metodologis
Satu seed dan satu run per konfigurasi (tanpa interval kepercayaan); seleksi di validasi kecil (285 gambar); test kecil (158 gambar, 44 instance `no_seatbelt`) sehingga selisih kecil antar metrik tidak bermakna statistik.
