# Recovery Runbook — Seatbelt Check Demo

Tujuan: memulihkan proyek setelah laptop berganti/rusak, model terhapus, dataset hilang, atau dependency lama gagal. **Prinsip:** cek lokal → backup → sumber → unduh ulang; training ulang adalah opsi terakhir.

## Skenario
- Laptop berganti/rusak · File model terhapus · Dataset tidak tersedia (Kaggle milik akun lain/URL Roboflow berubah) · Dependency versi lama gagal dipasang

## Inventaris minimum
| Item | Nilai | Lokasi |
|---|---|---|
| Repo + commit diaudit | `https://github.com/MENSTRUE/Seatbelt-Check-Demo.git` @ `15ee927` | GitHub (+ salinan lokal `D:\porto\100 day\day 52`) |
| Backup kedua repo | **Belum ada/tercatat** | — |
| Checkpoint | `champion_best.pt` SHA `8429ab79…f618`; `champion_best.onnx` SHA `934d5fdd…a4d4` | Di Git (`models/`) |
| Backup kedua model | **Belum ada/tercatat** | — |
| Arsip dataset | 4 ZIP + SHA di [dataset card](dataset_card.md#checksum-arsip-asli-reportsinput_package_manifestjson) | `D:\porto\dataset-archives\day-52-seatbelt\` |
| Dataset Kaggle | `loliwibu/day-52-dataset` (akses: Belum diverifikasi) | Kaggle |
| Bukti penelitian | `reports/`, `runs/`, `evaluation/`, notebook | Di Git |
| Dependency | `backend/requirements.txt`, `frontend/package-lock.json`, `reports/environment.json` | Di Git |
| Secrets | Tidak ada yang dibutuhkan oleh proyek ini | — |

## Jalur A: jalankan tanpa melatih ulang
1. Clone: `git clone https://github.com/MENSTRUE/Seatbelt-Check-Demo.git` lalu `git checkout 15ee927`.
2. Jika `models/` hilang: `git checkout 15ee927 -- models/`.
3. Verifikasi hash (lihat [model card](model_card.md#pemulihan-checkpoint)). Jika tidak cocok → hentikan, jangan pakai berkas itu.
4. Pasang environment dan jalankan tes: langkah di [reproducibility.md](reproducibility.md#jalur-a--inference-tanpa-training-ulang).
5. Jalankan aplikasi; periksa `/api/health` (`ok`) dan `/api/model` (`sha256_matches_report: True`).
6. Catat hasil/galat di bagian "Setelah pulih".

## Jalur B: training ulang bila model tidak tersedia
1. Periksa akses dataset ([dataset card](dataset_card.md#cara-memulihkan-dataset)): arsip lokal → backup → Kaggle → Roboflow (versi sama).
2. Cocokkan versi, SHA-256 arsip, jumlah gambar (6.111/285/158 sumber utama).
3. Buat notebook Kaggle (GPU T4, Internet ON), sesuaikan `ROOT`, jalankan semua sel (≈1,5 jam; estimasi).
4. Bandingkan: split 6.102/285/158, `split_sha256 61530ddd…eacb4c5`, mAP50-95 validasi ≈ 0,54 (toleransi belum baku).
5. Arsipkan checkpoint baru, hitung SHA-256, perbarui [registri model](../registri/REGISTRI_MODEL.csv), model card, dan `reports/`.
6. **Jangan** menimpa hasil lama tanpa label versi baru.

## Backup yang disarankan (belum dilakukan — status UNKNOWN)
| Artefak | Salinan kedua yang disarankan | Cara verifikasi |
|---|---|---|
| Arsip dataset (±1,2 GB) | Disk eksternal atau penyimpanan awan privat (lisensi CC BY 4.0 memperbolehkan salinan privat dengan atribusi) | Hitung ulang SHA-256 dan cocokkan tabel |
| Model + laporan | GitHub Release `v0.1-day52` berisi `champion_best.*` (atau pertahankan di Git) | `Get-FileHash` |
| Notebook + `reports/` | Sudah di Git; tambahkan mirror/arsip ZIP | `git clone` bersih lalu `pytest` |
```powershell
# Contoh membuat salinan kedua + manifest hash (sesuaikan tujuan)
$Dst = "E:\backup\day52_$(Get-Date -Format yyyyMMdd)"
New-Item -ItemType Directory -Path $Dst -Force | Out-Null
Copy-Item 'D:\porto\dataset-archives\day-52-seatbelt\*.zip' $Dst
Copy-Item 'D:\porto\100 day\day 52\models','D:\porto\100 day\day 52\reports' $Dst -Recurse
Get-ChildItem $Dst -Recurse -File | Get-FileHash -Algorithm SHA256 | Export-Csv "$Dst\SHA256_manifest.csv" -NoTypeInformation
```
Uji pemulihan secara berkala (mis. tiap kuartal): clone bersih → Jalur A → `pytest`.

## Setelah pulih
Perbarui inventaris di atas, lokasi backup, dan prosedur yang ternyata tidak bekerja; tambahkan hasil ke [quality gate](quality_gate.md).
