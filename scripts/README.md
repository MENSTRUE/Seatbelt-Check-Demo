# Scripts

## `run.ps1` — peluncur interaktif (Windows PowerShell 5.1+)
```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run.ps1
```
| Opsi | Aksi |
|---|---|
| 1 | Periksa Python/Node/npm dan bandingkan SHA-256 `models\champion_best.onnx` dengan `reports\onnx_verification.json` |
| 2 | Buat `backend\.venv` dan pasang `backend\requirements.txt` |
| 3 | `npm install` di `frontend` |
| 4 | Jalankan tes backend (`pytest -v`) |
| 5 / 6 | Jalankan backend (port 8000) / frontend (port 5173) di jendela terpisah |
| 7 | Jalankan keduanya, tunggu `/api/health`, buka browser |
| 8 | Tampilkan health dan kartu model dari API |
| 9 | Kirim satu gambar dari terminal (`curl.exe`) dan cetak verdict + kotak |
| 10 | Build produksi frontend |

**Keamanan:** skrip hanya membuat `backend\.venv` dan `frontend\node_modules`; tidak menghapus/memindahkan berkas proyek. Hentikan server dengan menutup jendelanya atau `Ctrl+C`.

**Status:** dipakai pengembang di Windows (lihat screenshot); **belum diuji di mesin bersih**. Port tetap (8000/5173) — ubah di bagian atas skrip bila bentrok.
