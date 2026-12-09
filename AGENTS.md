# AGENTS.md — Aturan Operasional untuk Coding Agent

Dokumen ini mengikat setiap agen/pengembang yang mengubah repository **Seatbelt Check Demo**. Pelengkap: [`backend/AGENTS.md`](backend/AGENTS.md), [`frontend/AGENTS.md`](frontend/AGENTS.md). Aturan komponen **melengkapi**, tidak menggantikan, aturan ini.

## 1. Konteks
Prototipe riset deteksi sabuk pengaman (YOLO11n → ONNX → FastAPI → React). Bukan produk keselamatan tersertifikasi.

## 2. Prioritas sumber kebenaran
1. Artefak di `reports/` (JSON/CSV/YAML) dan `models/` (checksum).
2. Kode di `backend/`, `frontend/`, `notebooks/`.
3. `README.md` dan `docs/id/`.
4. Memori/percakapan — **bukan** sumber kebenaran.
Jika dokumen bertentangan dengan artefak, artefak menang; perbaiki dokumen.

## 3. Invarian filesystem
- Folder `notebooks/ models/ reports/ assets/ backend/ frontend/ docs/ scripts/` tetap ada. Jangan buat `datasets/` atau folder root baru tanpa alasan teknis tertulis.
- Jangan menimpa/menghapus artefak (`reports/*`, `models/*`, notebook) tanpa memeriksa referensi dan `git grep` nama berkasnya.
- Berkas kosong hanya `.gitkeep` untuk folder yang perlu dilacak.

## 4. Integritas model dan checkpoint
- Urutan kelas **tetap**: `0 = seatbelt`, `1 = no_seatbelt` (dibaca dari metadata ONNX; remap dari dataset sumber `1-k` dilakukan di notebook).
- Setelah mengubah `models/`, hitung ulang SHA-256, perbarui `docs/registri/REGISTRI_MODEL.csv`, `docs/id/model_card.md`, dan `reports/onnx_verification.json` hanya jika diverifikasi ulang.
- Jangan klaim ONNX/inference berhasil tanpa menjalankan tes (`backend/tests`).

## 5. Dataset, leakage, dan reproducibility
- Jangan commit data mentah/gambar dataset baru ke repo (lisensi dan privasi). Simpan URL sumber + hash.
- Split beku: `reports/frozen_split.csv` + `split_sha256` di `reports/split_summary.json`. Perubahan split = eksperimen baru, **bukan** pengganti hasil lama.
- Test tidak boleh dipakai untuk memilih model/threshold. Jangan evaluasi ulang lalu menimpa metrik lama; simpan sebagai versi baru berlabel.
- Catat seed, versi dependency, dan perangkat untuk setiap eksperimen baru.

## 6. Kejujuran ilmiah
Selalu bedakan: implemented vs planned; validated vs tested; validasi vs test; deteksi vs klasifikasi; confidence vs akurasi; prototipe vs produksi. Angka hanya dari artefak; jika tidak ada tulis `Belum dievaluasi`.

## 7. Standar kode
- **Backend:** modular (`api/core/inference/schemas/services`), validasi input eksplisit, kontrak Pydantic, tidak ada prediksi palsu, penanganan kegagalan muat model.
- **Frontend:** komponen modular, tipe di `src/types/api.ts` selaras dengan `backend/app/schemas/prediction.py`, state loading/error/kosong, tidak mensimulasikan hasil.
- Perubahan kontrak API → ubah schema, tipe frontend, tes, dan `docs/id/architecture.md` dalam satu PR.

## 8. Keamanan dan privasi
- Jangan commit secret, `.env` asli, atau data pribadi. Hanya `.env.example`.
- Gambar unggahan tidak boleh disimpan/di-log. Jangan menambah autentikasi palsu; jika deploy publik, tambah auth + rate limit + batas ukuran proxy.
- Peringatan privasi gambar contoh (wajah/plat) tetap ada pada dokumentasi.

## 9. Pengujian
Sebelum merge: `python -m pytest` di `backend/` (harus lulus), `npm run build` di `frontend/`, dan tes manual unggah gambar. Tes baru wajib mencakup kasus gagal.

## 10. Sinkronisasi dokumentasi
Ubah kode/metrik/model → perbarui `README.md`, `docs/id/*`, registri CSV, dan `docs/id/quality_gate.md` pada commit yang sama. Bahasa utama Indonesia; English hanya ringkasan di `docs/en/` kecuali diminta lengkap.

## 11. Aturan aset
Screenshot hanya dari aplikasi yang benar-benar berjalan; grafik hanya dari eksekusi nyata. Dilarang placeholder atau contoh prediksi fiktif.

## 12. Definition of Done
Kode + tes lulus; dokumen selaras; `git diff` ditinjau; tautan relatif valid; status fitur jujur (Berjalan / Belum diuji / Direncanakan); quality gate diperbarui.

## 13. Git
Commit kecil, format `tipe(area): ringkasan` (`feat`, `fix`, `docs`, `chore`, `test`). Jangan force-push `main`. Jangan commit `.venv/`, `node_modules/`, `dist/`, `_backup_*/`.

## 14. Larangan
Mengarang metrik/URL unduhan; mengganti nama folder utama; menimpa checkpoint tanpa checksum; menandai fitur selesai karena sekadar direncanakan; memuat checkpoint `.pkl/.joblib` dari sumber tak tepercaya.

## 15. Checklist perubahan
- [ ] Artefak/metrik dicocokkan ke berkas sumber
- [ ] Tes lulus  - [ ] Build lulus  - [ ] Dokumen + registri diperbarui
- [ ] Tidak ada secret/data privat  - [ ] Tautan valid  - [ ] `git diff` ditinjau
