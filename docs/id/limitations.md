# Keterbatasan dan Batas Klaim

Prototipe riset. Daftar ini berisi keterbatasan yang **diketahui**; kondisi tidak diketahui ditandai.

## Data
1. **Satu sumber latih** (Roboflow *Seat Belt v1*); 4 sumber lain hanya diaudit. Generalisasi lintas sumber **belum diukur**.
2. **Riwayat test tidak diketahui** ("unknown prior exposure"): test bukan jaminan buta.
3. **Kemungkinan bingkai video berdekatan lintas split.** Nama berkas berbentuk cap waktu milidetik (mis. `1625227980266_jpg`, `1625227980307_jpg` pada `frozen_split.csv`). Audit hanya exact SHA/piksel/keluarga nama/dHash identik; **tidak** menjamin bebas near-duplicate. Dampak: metrik dapat terlalu optimis. *Status: indikasi, belum diverifikasi.*
4. **Augmentasi Roboflow** (±3×) pada train menggandakan sampel mirip; split kebersihan keluarga nama lulus, tetapi tidak membuktikan independensi visual.
5. **Kelas tidak seimbang** (±70–75% `seatbelt`); instance `no_seatbelt` di test hanya 44.
6. **Resize *stretch* 640×640** dari sumber mengubah rasio aspek; aplikasi memakai letterbox sehingga distribusi masukan dapat berbeda untuk gambar non-persegi.
7. **Noise anotasi tidak diaudit manual**; label dipercaya dari sumber.
8. Gambar dapat memuat wajah/plat → risiko privasi.

## Model dan evaluasi
9. Seleksi champion di validasi kecil (285 gambar), satu seed, selisih 0,0117 mAP50-95 → tidak bermakna statistik.
10. Tidak ada interval kepercayaan, kalibrasi confidence, atau pemilihan threshold operasi; default API 0,25 hanya konvensi.
11. **Verdict tingkat gambar adalah aturan turunan tanpa evaluasi akurasi.** Satu deteksi `no_seatbelt` menandai seluruh gambar.
12. **Paritas ONNX** hanya pada satu tensor sintetis; **paritas pra-proses aplikasi** (Pillow) vs Ultralytics (OpenCV) belum diuji pada foto bersih.
13. **Tidak ada evaluasi eksternal**, tidak ada uji kamera armada nyata, siang/malam, lintas negara, atau oklusi.
14. Perbandingan baseline/candidate bukan ablation terkontrol.
15. Deteksi menunjukkan "terlihat sabuk menurut anotasi", **bukan** pemakaian sabuk yang benar dan bukan kepatuhan hukum.

## Aplikasi dan operasional
16. Tanpa autentikasi, rate limit, TLS, atau logging; hanya lokal.
17. Tidak ada tes UI otomatis; `run.ps1` belum diuji pada mesin bersih.
18. Inference CPU saja; latensi 70–110 ms (Linux uji) hingga ±289 ms (screenshot mesin pengembang) — bukan tolok ukur terkontrol.
19. Berkas `LICENSE` memuat placeholder `[YOUR NAME]`; `models/champion.onnx` duplikat; `.env.example` memuat variabel yang tidak dibaca kode.
20. **Lisensi:** bobot dari Ultralytics YOLO11 (AGPL-3.0) dan data CC BY 4.0 → tinjauan diperlukan sebelum penggunaan komersial/layanan publik.

## Reproducibility
21. Training ulang **belum direproduksi** di lingkungan bersih; notebook terikat path Kaggle; hash checkpoint tidak dijamin identik antar-run.
22. Tidak ada backup kedua dataset/model yang terdokumentasi; dataset Kaggle `loliwibu/day-52-dataset` milik akun lain dengan akses tidak terverifikasi.

## Prioritas perbaikan
Lihat roadmap di [README](../../README.md#roadmap): P1 (lisensi, paritas pra-proses, uji mesin bersih) → P2 (audit near-duplicate, evaluasi eksternal) → P3 (kebersihan repo, backup).
