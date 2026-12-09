# Frontend — Seatbelt Check Demo

**Status: berjalan** — `npm run build` lulus (2026-12-09) dan aplikasi terlihat berjalan pada screenshot pengembang. Belum ada tes UI otomatis.

![UI berjalan](../assets/screenshots/Screenshot%202026-12-09%20093727.png)

*Gambar 1 — UI dengan hasil: panel verdict, slider sensitivitas, tabel deteksi, tombol ekspor JSON. Masukan adalah gambar contoh yang sudah memuat kotak biru hasil render notebook; kotak hijau berasal dari API.*

## Stack
React 18.3.1 + TypeScript 5.6.3 + Vite 5.4.21 (kunci di `package-lock.json`). Satu stylesheet (`src/styles/global.css`) dengan token tema terang/gelap; tanpa framework UI.

## Struktur
```text
frontend/src
├── main.tsx
├── pages/InspectPage.tsx        # tata letak, pengecekan ulang berjeda 350 ms, ekspor JSON
├── components/                  # UploadZone, DetectionView, VerdictPlate, Controls, DetectionTable, ModelPanel
├── hooks/useBackend.ts          # status API/model; prediksi dengan pembatalan permintaan usang
├── services/api.ts              # fetch + pesan galat terbaca
├── types/api.ts                 # tipe yang mencerminkan backend/app/schemas/prediction.py
└── styles/global.css
```
Tidak ada routing (satu halaman).

## Integrasi API
Browser memanggil `/api/*`; Vite (dev dan preview) meneruskan ke `VITE_BACKEND_URL` (default `http://127.0.0.1:8000`) sehingga tidak perlu CORS di pengembangan. Perubahan skema backend harus diikuti `src/types/api.ts`.

## State yang ditangani
API offline · model belum dimuat · kosong (belum ada foto) · loading · hasil lama redup saat dicek ulang · galat API (400/413/415/422/503) · tanpa deteksi (`inconclusive`) · hasil dengan kotak. Validasi sisi klien: tipe JPEG/PNG/WebP dan ≤ 8 MB sebelum unggah. Panel "About the model and its limits" menampilkan metrik dari `/api/model` beserta batas klaim.

## Setup dan menjalankan (PowerShell)
```powershell
Set-Location "D:\porto\100 day\day 52\frontend"
npm install
$env:VITE_BACKEND_URL = "http://127.0.0.1:8000"
npm run dev        # http://localhost:5173
npm run build      # type-check + build ke dist/
npm run preview    # http://localhost:4173
```
Atau gunakan `scripts\run.ps1` (opsi 3, 6, 7).

## Keterbatasan UX
- Font Barlow/Barlow Condensed dimuat dari Google Fonts (offline → font sistem).
- Teks antarmuka berbahasa Inggris; belum ada i18n.
- Verdict adalah aturan turunan (ditampilkan bersama aturannya); metrik yang tampil dibaca dari `reports/` lewat API.
- Tidak ada tes UI otomatis; pengujian = build + uji manual/skrip peramban.
