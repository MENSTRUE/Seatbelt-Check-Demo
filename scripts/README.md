# Scripts

## `run.ps1` — interactive launcher (Windows PowerShell 5.1+)
```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run.ps1
```
| Option | Action |
|---|---|
| 1 | Check Python/Node/npm and compare `models\champion_best.onnx` SHA-256 with `reports\onnx_verification.json` |
| 2 | Create `backend\.venv` and install `backend\requirements.txt` |
| 3 | `npm install` in `frontend` |
| 4 | Run backend tests (`pytest -v`) |
| 5 / 6 | Start backend (port 8000) / frontend (port 5173) in their own windows |
| 7 | Start both, wait for `/api/health`, open the browser |
| 8 | Show health and model card from the API |
| 9 | Send one image from the terminal (`curl.exe`) and print the verdict + boxes |
| 10 | Production build of the frontend |

Safety: the script only creates `backend\.venv` and `frontend\node_modules`; it does not delete or move project files. Stop servers by closing their windows or pressing `Ctrl+C` in them.
