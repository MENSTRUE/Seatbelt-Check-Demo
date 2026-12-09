# Reproducibility dan Instalasi

Dua jalur terpisah. **Status:** Jalur A telah dijalankan pada Linux (tes) dan di mesin Windows pengembang (screenshot); keduanya belum diuji di mesin **bersih**. Jalur B (training ulang) **belum direproduksi** di lingkungan bersih.

## Prasyarat
| Kebutuhan | Versi diuji / disarankan |
|---|---|
| Python | 3.10+ (tes dijalankan pada 3.12 Linux; versi di mesin Windows pengembang: Belum diverifikasi) |
| Node.js / npm | Node 22 / npm 10 diuji di Linux; Node 18+ disarankan |
| Git | terbaru |
| PowerShell | 5.1+ |
Perangkat keras: CPU biasa cukup untuk inference (±70–110 ms di Linux uji; 289 ms pada screenshot mesin pengembang).

## Jalur A — Inference tanpa training ulang
```powershell
# 1. Clone (checkpoint sudah ada di Git)
Set-Location "D:\porto"
git clone https://github.com/MENSTRUE/Seatbelt-Check-Demo.git "day 52"
Set-Location "D:\porto\day 52"
git checkout 15ee927        # versi yang diaudit; lewati untuk memakai main

# 2. Verifikasi checksum
Get-FileHash .\models\champion_best.onnx -Algorithm SHA256   # 934d5fdd096a442297cfbeb44fb0fd340f39dd6f4c31fd5321f61c5a3423a4d4
Get-FileHash .\models\champion_best.pt   -Algorithm SHA256   # 8429ab79de9fee8c298b5d5327ec85e7dc0fbc5608aa357aafde50e12af1c618

# 3. Environment backend
Set-Location .\backend
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 4. Smoke test (harus: 10 passed)
.\.venv\Scripts\python.exe -m pytest -v

# 5. Jalankan API
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```
Terminal kedua:
```powershell
Set-Location "D:\porto\day 52\frontend"
npm install
$env:VITE_BACKEND_URL = "http://127.0.0.1:8000"
npm run dev        # buka http://localhost:5173
```
Health check: `Invoke-RestMethod http://127.0.0.1:8000/api/health` → `status: ok`, `model_loaded: True`. Atau pakai menu interaktif: `powershell -ExecutionPolicy Bypass -File .\scripts\run.ps1`.

Memastikan bobot termuat: `Invoke-RestMethod http://127.0.0.1:8000/api/model` → `sha256_matches_report: True`.

## Jalur B — Training ulang (Kaggle)
Notebook memakai path Kaggle (`ROOT`, `OUT`, `WORK`) sehingga **tidak langsung berjalan lokal**. Prosedur:
1. Siapkan akses data resmi/backup: lihat [dataset card](dataset_card.md#cara-memulihkan-dataset). Pastikan hash arsip cocok.
2. Di Kaggle: buat dataset pribadi dari arsip (minimal *Seat Belt v1*; notebook mengaudit semua `data.yaml` yang ditemukan), lampirkan ke notebook, **aktifkan GPU T4 dan Internet** (notebook `pip install ultralytics` dan mengunduh `yolo11n.pt`/`yolo11s.pt`).
3. Ubah `ROOT` di sel 1 ke path dataset Anda. Jika Anda hanya melampirkan sebagian sumber, `EXPECTED` pada sel 3 harus disesuaikan agar tidak gagal.
4. Jalankan semua sel (perkiraan: audit ±15 mnt untuk 27.472 gambar, latih baseline ±23 mnt + candidate ±42 mnt; **estimasi dari log, bukan jaminan**).
5. Cocokkan hasil: jumlah split **6.102/285/158**, `split_sha256` `61530ddd…eacb4c5`, dan metrik terhadap tabel di [evaluation.md](evaluation.md).
6. **Toleransi:** belum ditetapkan. Kemungkinan perbedaan akibat nondeterminisme GPU, versi Ultralytics/torch, dan perilaku `deterministic=True`; jangan mengharapkan SHA-256 checkpoint identik. Anggap reproduksi sukses secara praktis jika mAP50-95 validasi berada dekat 0,54 — ambang ini adalah **saran, bukan standar teruji**.
7. Simpan checkpoint, perbarui [`../registri/REGISTRI_MODEL.csv`](../registri/REGISTRI_MODEL.csv), `reports/`, dan model card.

Versi dependency run asli: Python 3.13.16, torch 2.11.0+cu130, Ultralytics 8.4.229, onnx 1.23.2 (`reports/environment.json`, log notebook).

## Menjalankan tes
```powershell
Set-Location "D:\porto\day 52\backend"
.\.venv\Scripts\python.exe -m pytest -v          # 10 tes
Set-Location "..\frontend"
npm run build                                     # type-check + build
```
Tes backend yang ada: health, kartu model vs `reports/` (SHA, kelas, bentuk), prediksi gambar nyata (batas kotak), monotonisitas threshold, gambar kosong, tipe salah, gambar korup, berkas kosong, threshold tak valid, NMS. **Belum ada tes UI otomatis.**
