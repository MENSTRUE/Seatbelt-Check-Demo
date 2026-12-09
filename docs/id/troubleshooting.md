# Troubleshooting

Format: gejala → kemungkinan penyebab → pemeriksaan → solusi → verifikasi. Kasus yang **belum pernah terjadi/diuji** ditandai.

| # | Gejala | Penyebab kemungkinan | Pemeriksaan | Solusi | Verifikasi |
|---|---|---|---|---|---|
| 1 | UI menampilkan "API offline" / pesan tidak bisa terhubung port 8000 | Backend belum jalan, port bentrok, atau `VITE_BACKEND_URL` salah | `Invoke-RestMethod http://127.0.0.1:8000/api/health`; `Get-NetTCPConnection -LocalPort 8000` | Jalankan backend (run.ps1 opsi 5); ganti port di `uvicorn --port` dan `VITE_BACKEND_URL` | Lencana UI "Model ready" |
| 2 | `/api/health` → `degraded`, `model_loaded: false` | `models/champion_best.onnx` hilang/rusak, `MODEL_PATH` salah, `onnxruntime` tidak terpasang | Baca `detail` pada respons; `Test-Path .\models\champion_best.onnx`; `Get-FileHash` | Pulihkan model ([model card](model_card.md#pemulihan-checkpoint)); pasang ulang `requirements.txt` | `/api/health` → `ok` |
| 3 | `/api/model` menampilkan `sha256_matches_report: false` | Berkas model berbeda dari yang diverifikasi | Bandingkan hash dengan `reports/onnx_verification.json` | Pulihkan dari commit `15ee927`; jangan abaikan sebelum dijelaskan | `true` |
| 4 | `415 Unsupported file type` | Bukan JPEG/PNG/WebP, atau ekstensi menipu | Cek tipe berkas | Konversi gambar | Unggah ulang berhasil |
| 5 | `413` | >8 MB atau >40 MP | Cek ukuran | Perkecil gambar atau naikkan `MAX_UPLOAD_MB`/`MAX_IMAGE_PIXELS` | 200 OK |
| 6 | Verdict `inconclusive` pada foto yang jelas | Di bawah `conf`; domain jauh dari data latih; sudut/pencahayaan | Turunkan slider confidence (mis. 0,10) | Gunakan foto kabin yang lebih mirip data latih; ini **batas model**, bukan bug | Kotak muncul pada threshold lebih rendah |
| 7 | Skor berbeda dari gambar contoh notebook | Gambar contoh adalah render dengan kotak tergambar; untuk gambar bukan 640×640 resize Pillow ≠ OpenCV | Bandingkan memakai foto uji asli (belum tersedia di repo) | Uji paritas pada foto bersih (roadmap P1) | **Belum diuji** |
| 8 | `run.ps1`: "running scripts is disabled" | ExecutionPolicy | `Get-ExecutionPolicy -List` | `powershell -ExecutionPolicy Bypass -File .\scripts\run.ps1` | Menu tampil |
| 9 | `py` / `python` tidak dikenali | Python tidak ada di PATH | `py -0` / `python --version` | Instal Python 3.10+ dan centang *Add to PATH* | Versi tampil |
| 10 | `npm` tidak dikenali / `npm install` gagal | Node tidak terpasang / jaringan | `node --version` | Instal Node 18+ LTS | `npm run build` sukses |
| 11 | Font tampak berbeda | Google Fonts tidak termuat (offline) | — | Abaikan (fallback sistem) | — |
| 12 | `pip install` gagal untuk numpy/onnxruntime | Versi Python terlalu lama/baru untuk roda biner | `py -3 --version` | Gunakan Python 3.10–3.13 | `pytest` lulus |
| 13 | `pytest`: tes real image dilewati (`skip`) | `assets/examples/test_prediction_*.jpg` tidak ada | `Test-Path .\assets\examples` | Pulihkan folder contoh | 10 passed |
| 14 | Notebook Kaggle gagal mengunduh `yolo11n.pt` / pip | Internet dimatikan | Pengaturan notebook | Aktifkan Internet | Sel training berjalan |
| 15 | Notebook: `RuntimeError Duplicate source key` / `Ambiguous split` | Dataset terlampir berisi export ganda atau struktur split ganda | Lihat nama folder di `/kaggle/input` | Lampirkan tiap versi sekali | Sel 3 selesai |
| 16 | Hash arsip tidak cocok dengan dataset card | Arsip berubah/versi Roboflow berbeda | `Get-FileHash` | Unduh ulang versi yang sama atau perbarui registri dengan penjelasan | Hash cocok |
| 17 | `git push` ditolak (berkas >100 MiB) | Checkpoint/ZIP besar baru | `git ls-files -s` + ukuran | Gunakan Git LFS atau Releases ([panduan](../../README.md#keamanan-privasi-dan-lisensi)) | Push berhasil |

Jika masalah tidak tercantum, catat pesan galat lengkap dan perbarui tabel ini.
