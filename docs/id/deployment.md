# Deployment

**Status:** hanya **server lokal** untuk pengembangan/demonstrasi. Tidak ada deployment publik, autentikasi, atau pemantauan.

## Konfigurasi (`.env` di root repo; contoh `.env.example`)
| Variabel | Default | Dipakai oleh |
|---|---|---|
| `MODEL_PATH` | `models/champion_best.onnx` | backend |
| `REPORTS_DIR` | `reports` | backend (kartu model) |
| `MAX_UPLOAD_MB` / `MAX_IMAGE_PIXELS` | 8 / 40.000.000 | backend |
| `DEFAULT_CONF` / `DEFAULT_IOU` / `MAX_DETECTIONS` | 0,25 / 0,45 / 100 | backend |
| `CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000` | backend |
| `VITE_BACKEND_URL` | `http://127.0.0.1:8000` | proxy Vite (`frontend/.env`) |
Catatan: `APP_ENV`, `APP_HOST`, `APP_PORT`, `FRONTEND_PORT`, `MODEL_DEVICE` ada di `.env.example` tetapi **tidak dibaca kode** saat ini (host/port diatur lewat argumen `uvicorn`); `MODEL_DEVICE` tidak berpengaruh (CPU saja).

## Menjalankan
Lihat [reproducibility.md](reproducibility.md) (Jalur A) atau menu `scripts/run.ps1` (opsi 7 menjalankan keduanya dan membuka browser).

Build produksi UI: `npm run build` → `frontend/dist/`. Folder ini perlu disajikan oleh web server yang juga meneruskan `/api` ke backend (proxy Vite hanya untuk dev/preview).

## Pertimbangan keamanan sebelum diekspos
- Tidak ada autentikasi/rate limiting → tambahkan reverse proxy (TLS, auth, batas laju, batas ukuran body).
- Unggahan: validasi MIME + format decode + batas ukuran/piksel sudah ada; belum ada pemindaian malware atau sandbox decode.
- Jalankan `uvicorn` tanpa `--reload` dan tanpa binding ke `0.0.0.0` kecuali di balik proxy.
- Gambar mungkin memuat orang/plat → tinjau kewajiban privasi (mis. persetujuan, retensi). API tidak menyimpan gambar.
- Lisensi: AGPL-3.0 (Ultralytics) pada bobot dan lisensi CC BY 4.0 data perlu ditinjau untuk layanan publik/komersial.

## Daftar kesiapan (readiness)
| Item | Status |
|---|---|
| Berjalan lokal | PASS (bukti: tes + screenshot) |
| Smoke test otomatis backend | PASS (10 tes) |
| Tes UI otomatis | **FAIL / belum ada** |
| Autentikasi, rate limit, TLS | **Belum ada** |
| Logging/monitoring | **Belum ada** |
| Evaluasi pada domain target | **Belum ada** |
| Tinjauan lisensi AGPL/CC BY | **Belum dilakukan** |
| Siap produksi | **Tidak** |
