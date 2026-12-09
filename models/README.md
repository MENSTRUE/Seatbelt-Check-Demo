# Models

Registri model: [`docs/registri/REGISTRI_MODEL.csv`](../docs/registri/REGISTRI_MODEL.csv) · Kartu lengkap: [`docs/id/model_card.md`](../docs/id/model_card.md).

| Berkas | Format | Ukuran (byte) | SHA-256 | Catatan |
|---|---|---|---|---|
| `champion_best.pt` | PyTorch (Ultralytics YOLO11n) | 5.503.450 | `8429ab79de9fee8c298b5d5327ec85e7dc0fbc5608aa357aafde50e12af1c618` | Checkpoint champion = `reports/champion.json` |
| `champion_best.onnx` | ONNX opset 17, batch tetap 1 | 10.624.999 | `934d5fdd096a442297cfbeb44fb0fd340f39dd6f4c31fd5321f61c5a3423a4d4` | **Dipakai backend**; = `reports/onnx_verification.json` |
| `champion.onnx` | ONNX | 10.624.999 | sama dengan di atas | Duplikat byte-identik (tidak dipakai; kandidat dihapus) |

## Kontrak model
| Aspek | Nilai |
|---|---|
| Tugas | Deteksi objek |
| Kelas (urutan tetap) | `0 = seatbelt`, `1 = no_seatbelt` |
| Input | `images float32 [1,3,640,640]`, RGB, 0–1, NCHW; letterbox pad 114 |
| Output | `output0 [1,6,8400]` = `cx,cy,w,h` + 2 skor kelas; tanpa NMS (NMS dilakukan backend) |
| Metrik | val mAP50-95 0,5391; test 0,4896 (lihat evaluation.md) |

## Resep inference tanpa Ultralytics
Lihat `backend/app/inference/yolo_onnx.py` (letterbox → ONNX Runtime → NMS per kelas → skala balik). Contoh cek muat model: [model_card](../docs/id/model_card.md#inference-contract-api).

## Verifikasi dan pemulihan
```powershell
Get-FileHash -LiteralPath .\models\champion_best.pt   -Algorithm SHA256
Get-FileHash -LiteralPath .\models\champion_best.onnx -Algorithm SHA256
```
Jika berkas hilang: `git checkout 15ee927 -- models/`. Sumber unduhan terverifikasi hanya repository ini (tidak ada Release/LFS). `.pt` adalah pickle: muat hanya dari sumber tepercaya.

## Batasan
Satu sumber data; paritas ONNX hanya satu tensor sintetis; bobot kandidat YOLO11s tidak disimpan; bobot diturunkan dari Ultralytics (AGPL-3.0).
