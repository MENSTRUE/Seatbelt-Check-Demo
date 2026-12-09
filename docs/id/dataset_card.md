# Dataset Card — Seatbelt Check Demo (Day 52)

> Sumber fakta: `reports/source_registry.json`, `reports/class_counts.csv`, `reports/input_package_manifest.json`, `reports/input_flatten_audit.json`, `reports/split_summary.json`, notebook bagian 1–3. Hal yang tidak ada di artefak ditandai **Belum diverifikasi**.

## Identitas ringkas
| Bidang | Isi |
|---|---|
| Penyedia | Pengguna Roboflow Universe (5 proyek berbeda; "Provided by a Roboflow user") |
| Format | YOLOv8 (gambar + `.txt` label `class x_center y_center w h` ternormalisasi) |
| Total gambar di 5 export | 27.472 (hitungan runtime notebook; audit: 27.457 `ok`, 14 `empty`, 1 `quarantine`) |
| Yang dilatih | **Hanya `seat-belt-3qghu` v1** → 6.545 gambar terpakai (train 6.102, val 285, test 158) |
| Lisensi (metadata export) | **CC BY 4.0** untuk kelima sumber; hak atas gambar dasar **belum diverifikasi independen** |
| Lokasi kerja asli (arsip ZIP) | `D:\porto\dataset-archives\day-52-seatbelt\` (4 ZIP; lihat tabel checksum) |
| Lokasi di Kaggle (saat training) | `/kaggle/input/datasets/loliwibu/day-52-dataset` (ID versi dataset Kaggle `23643230`, dari metadata notebook). Tautan web Kaggle dan status publik/private: **Belum diverifikasi** |
| Backup kedua | **Belum diverifikasi / belum tercatat** — path lokal bukan backup. Lihat [recovery_runbook](recovery_runbook.md) |
| Tanggal akses | Tanggal export Roboflow tercatat di tabel; tanggal unduh oleh pengguna: Belum diverifikasi. Paket arsip dibuat 2026-12-04 (`input_package_manifest.json`) |

## Registri sumber (5 dataset)
| Kunci | Nama | Versi | URL asli (dari metadata export) | Tgl export Roboflow | Kelas asli | Gambar (train/val/test) | Pra-proses Roboflow | Dipakai |
|---|---|---|---|---|---|---|---|---|
| `seat-belt-3qghu` | Seat Belt | 1 | https://universe.roboflow.com/grad-proj-n8q6d/seat-belt-3qghu/dataset/1 | 2024-03-13 | `NoSeatBelt`(0), `SeatBelt`(1) | 6.111 / 285 / 158 | Auto-orient, resize 640×640 *stretch*; augmentasi ×3 (rotasi ±15°, shear ±10°, noise 0,1%) | **Ya** |
| `seat-belt-detection-udcfg` | Seat-Belt Detection | 5 | https://universe.roboflow.com/2tech/seat-belt-detection-udcfg/dataset/5 | 2023-10-12 | `seat_belt` | 1.818 / 179 / 90 | Auto-orient, auto-contrast; augmentasi ×3 (shear, brightness, blur, noise) | Tidak |
| `seatbelt-detection-fimwe` | SeatBelt Detection | 2 | https://universe.roboflow.com/shivam-kumar-tl6qm/seatbelt-detection-fimwe/dataset/2 | 2026-09-18 | `helmet worn`, `no seatbelt`, `no-helmet`, `seatbelt worn` | 3.802 / 67 / 46 | Resize 640×640 *fit within*; augmentasi ×3 | Tidak |
| `seatbelt-detection-lb1ec` | Seatbelt Detection | 4 | https://universe.roboflow.com/seatbelttraining-7yh0f/seatbelt-detection-lb1ec/dataset/4 | 2023-06-15 | `no-seatbelt`, `seatbelt` | 7.323 / 696 / 352 | Resize 416×416 *stretch*; augmentasi ×3 | Tidak |
| `seatbelt_and_mobile_detection-1qojv-682lh` | Seatbelt and Mobile | 1 | https://universe.roboflow.com/skrpis/seatbelt_and_mobile_detection-1qojv-682lh/dataset/1 | 2026-12-01 | `mobile`, `no-seatbelt`, `seatbelt` | 4.663 / 1.419 / 463 | Resize 640×640 *stretch*; tanpa augmentasi | Tidak |

> Ketersediaan URL (masih hidup atau tidak) **belum dicek**; nilai di atas berasal dari metadata export, bukan dari kunjungan langsung. Alasan hanya satu sumber dipakai: kelima sumber memakai ontologi label berbeda (mis. `helmet`, `mobile`) dan sumber 1 memiliki dua kelas yang tepat sesuai target; mencampur tanpa pemetaan semantik yang disetujui berisiko label tidak konsisten (notebook, bagian 1).

### Jumlah kotak anotasi (seluruh split, per sumber)
Sumber `reports/class_counts.csv`.
| Sumber | Kelas | Kotak |
|---|---|---|
| seat-belt-3qghu | SeatBelt / NoSeatBelt | 5.734 / 2.449 |
| seat-belt-detection-udcfg | seat_belt | 2.556 |
| seatbelt-detection-fimwe | seatbelt worn / no seatbelt / helmet worn / no-helmet | 1.968 / 2.506 / 310 / 723 |
| seatbelt-detection-lb1ec | seatbelt / no-seatbelt | 6.646 / 1.805 |
| seatbelt_and_mobile_detection | no-seatbelt / seatbelt / mobile | 3.678 / 3.953 / 1.003 |

## Tujuan dan unit pengamatan
Unit = satu gambar kabin kendaraan; label = **kotak pembatas anotasi manusia (ground truth sumber, belum diverifikasi ulang secara manual)** untuk "sabuk dipakai" dan "tanpa sabuk". Ini bukan label kepatuhan hukum dan bukan bukti penggunaan sabuk yang benar. Peta ontologi visual per sumber: `assets/examples/*_ontology.png` (anotasi sumber, **bukan prediksi**).

## Struktur dan persiapan
1. ZIP asli (4 berkas, SHA-256 di bawah) disimpan **tanpa perubahan** dalam paket (`ZIP_STORED`), dibuka bersarang di Kaggle: 54.964 berkas data, 5 arsip bersarang diekstrak; 4 `data.yaml` duplikat berisi sama dipertahankan sebagai `data__duplicate_N.yaml` (`input_flatten_audit.json`).
2. Notebook menemukan sumber lewat `data.yaml`, menghitung split per sumber, dan mengaudit **setiap** gambar: SHA-256 berkas, SHA-256 piksel hasil decode, orientasi EXIF = 1, geometri YOLO (kelas valid, w/h > 0, kotak di dalam [0,1]), keluarga nama berkas (buang akhiran `.rf.<hash>`), dHash 64-bit.
3. Status: `ok` 27.457 · `empty` (label kosong) 14 · `quarantine` 1 (di `seat-belt-detection-udcfg` train). Pada sumber utama: 9 gambar train berlabel kosong dikeluarkan (6.111 → 6.102).
4. Remap label untuk training: `{NoSeatBelt:0, SeatBelt:1}` → `{seatbelt:0, no_seatbelt:1}` (`1-k`) dan kotak di-clip ke [0,1]; hasil ditulis ke `reports/runtime_data.yaml`.

### Checksum arsip asli (`reports/input_package_manifest.json`)
| Arsip (di `day-52-seatbelt/`) | Ukuran (byte) | SHA-256 |
|---|---|---|
| `Seat Belt.v1i.yolov8.zip` | 199.201.172 | `f52e0cc334f04fe9df5cb5fc22425c93cf247c81344254bbaa876c5d389916ee` |
| `SeatBelt detection.v2i.yolov8.zip` | 223.274.743 | `c85544948329061173c686e13ef09bbfae36f50ea38ce40a46857e050c70d8eb` |
| `seatbelt-detection.v4i.yolov8.zip` | 403.862.959 | `267e20b46569c0e8d5e80df6de641ad478b014efebddab1366ffa3df7c7196d5` |
| `seatbelt_and_mobile_detection.v1i.yolov8.zip` | 365.146.568 | `346967fea78a6876e969e736dd34ff59bc9caf928b31869415d80355f7e5598a` |
| `Seat-Belt Detection.v5i.yolov8` (udcfg v5) | — | **Tidak ada di manifest paket**; ada di input Kaggle. SHA-256 arsip: Belum diverifikasi |

## Audit dan split
- **Sumber utama (`seat-belt-3qghu`)** — split asli Roboflow dipertahankan; grup terhubung (SHA-256 berkas, SHA-256 piksel, keluarga nama) dipaksa berada di satu split (prioritas test > val > train). Hasil: **0 gambar dikeluarkan**, 0 grup dHash identik lintas split, dan assertion isolasi exact/piksel/keluarga lulus.
- **Split beku:** train 6.102 · val 285 · test 158; `split_sha256 = 61530ddd48c64291792fe6989e6d0b1e4e3c8ba1ff5819e8356dd6d1eeacb4c5` (berkas `reports/frozen_split.csv`; seed 42).
- **Distribusi kotak (indeks kelas sumber):** train SeatBelt 5.333 / NoSeatBelt 2.339; val 266 / 66; test 135 / 44 → **tidak seimbang** (±70–75% SeatBelt).
- **Augmentasi Roboflow:** train sumber utama berisi ±3 versi augmentasi per gambar asli (6.111 gambar dari ±2.037 sumber, perkiraan dari "3 versions"; **tidak diverifikasi**). Keluarga nama digabung agar versi augmentasi satu gambar tidak terpisah lintas split.

![Status audit per sumber](../../assets/plots/audit_status.png)

*Gambar 1 — Jumlah gambar per status audit dan sumber (dari notebook).*

![Distribusi split beku](../../assets/plots/frozen_split.png)

*Gambar 2 — Split beku sumber utama.*

## Batasan dan lisensi
- **Redistribusi:** CC BY 4.0 mensyaratkan atribusi dan pencantuman perubahan; kepastian hak atas gambar dasar tidak diverifikasi. Karena itu **data mentah tidak dimasukkan ke repo**; hanya contoh render prediksi (16 gambar uji) dan peta ontologi yang ada di `assets/examples/`. Tinjau ulang sebelum mempublikasikan gambar tersebut.
- **Privasi:** gambar dapat memuat wajah dan plat nomor. Jangan unggah/redistribusi dataset penuh.
- **Atribusi minimum:** "Seat Belt v1" oleh `grad-proj-n8q6d` (Roboflow Universe, CC BY 4.0) — tautan di tabel; pemilik sumber lain bila dipakai kelak.
- **Domain shift:** satu sumber, kemungkinan sudut/kamera/pencahayaan tertentu; resize *stretch* 640×640 mengubah rasio aspek.
- **Risiko kebocoran yang tidak tertutup:** nama berkas berbentuk cap waktu milidetik (mis. `1625227980266_jpg`) mengindikasikan **kemungkinan bingkai video berdekatan**; pemeriksaan hanya exact/piksel/keluarga/dHash identik, bukan kemiripan semantik. Lihat [limitations](limitations.md).
- **Noise anotasi:** tidak ada audit anotasi manual; 14 label kosong dan 1 karantina ditemukan otomatis.

## Cara memulihkan dataset
Urutan: **cek lokal → backup → Kaggle → sumber asli → unduh ulang**.
1. Lokal: periksa `D:\porto\dataset-archives\day-52-seatbelt\` dan cocokkan SHA-256 di atas:
```powershell
Get-ChildItem 'D:\porto\dataset-archives\day-52-seatbelt\*.zip' | Get-FileHash -Algorithm SHA256 | Select-Object Hash, Path
```
2. Backup kedua: **belum tercatat** — buat dan catat di [`docs/registri/REGISTRI_DATASET.csv`](../registri/REGISTRI_DATASET.csv).
3. Kaggle: lampirkan dataset `loliwibu/day-52-dataset` (milik akun lain; akses/izin **belum diverifikasi**) atau unggah ulang arsip sendiri sebagai dataset Kaggle pribadi.
4. Sumber asli: buka tiap URL di tabel → *Download Dataset* → format **YOLOv8** → pilih **versi yang sama** (v1, v2, v4, v5 …). Roboflow dapat mensyaratkan akun; versi/ketersediaan dapat berubah.
5. Validasi: jumlah gambar per split harus 6.111/285/158 (sebelum audit) lalu 6.102/285/158 (sesudah audit) untuk sumber utama, dan `split_sha256` di atas setelah menjalankan notebook.
