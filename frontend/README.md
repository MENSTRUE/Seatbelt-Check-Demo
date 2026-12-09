# Frontend — Seatbelt Check Demo

**Status: implemented; production build verified and tested end-to-end against the real backend (upload → boxes → verdict).**

## Stack
React 18 + TypeScript + Vite 5. No UI framework; one stylesheet (`src/styles/global.css`) with light/dark tokens.

## Structure
```text
frontend/src
├── main.tsx
├── pages/InspectPage.tsx        # page layout, debounced re-check on threshold change, JSON export
├── components/
│   ├── UploadZone.tsx           # drag & drop + picker, type/size checks before upload
│   ├── DetectionView.tsx        # photo + SVG boxes in original-pixel coordinates
│   ├── VerdictPlate.tsx         # verdict sign (seatbelt / no_seatbelt / inconclusive)
│   ├── Controls.tsx             # confidence and IoU sliders
│   ├── DetectionTable.tsx       # per-region list, hover-linked to boxes
│   └── ModelPanel.tsx           # metrics from /api/model with claim boundaries
├── hooks/useBackend.ts          # health/model status, prediction with abort of stale requests
├── services/api.ts              # fetch wrappers + readable API errors
└── types/api.ts                 # API contracts mirrored from backend schemas
```

## How it talks to the backend
The browser calls relative `/api/*`; the Vite dev/preview server proxies them to `VITE_BACKEND_URL` (default `http://127.0.0.1:8000`), so no CORS setup is needed in development.

## States handled
API offline, model not loaded, empty (no photo), loading, stale result while re-checking, API error messages (413/415/400…), no detections (inconclusive), result with boxes. Layout stacks on screens under 860 px; keyboard focus is visible; reduced motion respected.

## Run (Windows PowerShell)
```powershell
cd frontend
npm install
$env:VITE_BACKEND_URL = "http://127.0.0.1:8000"
npm run dev          # http://localhost:5173
npm run build        # type-check + production build to dist/
npm run preview      # serve dist/ on http://localhost:4173 (proxy still active)
```
Or use `scripts\run.ps1` (options 3, 6, 7).

## Limitations
- Fonts (Barlow, Barlow Condensed) load from Google Fonts; offline it falls back to system fonts.
- No automated UI tests yet; verification was a scripted browser run (Playwright) plus `npm run build`.
- Displayed metrics are read from the repo's `reports/` via the API, not computed by the frontend.
