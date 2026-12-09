<#
.SYNOPSIS
  Interactive launcher for Seatbelt Check Demo (Day 52): setup, test, run backend/frontend.
.USAGE
  powershell -ExecutionPolicy Bypass -File .\scripts\run.ps1
#>
$ErrorActionPreference = "Stop"
$Root        = Split-Path -Parent $PSScriptRoot
$BackendDir  = Join-Path $Root "backend"
$FrontendDir = Join-Path $Root "frontend"
$VenvPy      = Join-Path $BackendDir ".venv\Scripts\python.exe"
$BackendPort = 8000
$FrontendUrl = "http://localhost:5173"
$ApiUrl      = "http://127.0.0.1:$BackendPort"

function Say($msg, $color = "Cyan") { Write-Host $msg -ForegroundColor $color }
function Pause-Menu { Write-Host ""; Read-Host "Press Enter to return to the menu" | Out-Null }

function Invoke-SystemPython {
    param([Parameter(ValueFromRemainingArguments = $true)][string[]]$PyArgs)
    if (Get-Command py -ErrorAction SilentlyContinue) { & py -3 @PyArgs; return }
    if (Get-Command python -ErrorAction SilentlyContinue) { & python @PyArgs; return }
    throw "Python not found. Install Python 3.10+ from python.org and tick 'Add python.exe to PATH'."
}

function Test-Prereqs {
    Say "`n=== Prerequisites ==="
    Invoke-SystemPython --version
    if (Get-Command node -ErrorAction SilentlyContinue) { Write-Host "node $(node --version)" } else { Say "node not found (install Node.js 18+ LTS)" Yellow }
    if (Get-Command npm  -ErrorAction SilentlyContinue) { Write-Host "npm  $(npm --version)" }  else { Say "npm not found" Yellow }

    $model = Join-Path $Root "models\champion_best.onnx"
    if (-not (Test-Path $model)) { Say "MISSING models\champion_best.onnx" Red; return }
    $sha = (Get-FileHash $model -Algorithm SHA256).Hash.ToLower()
    $rep = Join-Path $Root "reports\onnx_verification.json"
    if (Test-Path $rep) {
        $expected = (Get-Content $rep -Raw | ConvertFrom-Json).sha256
        if ($sha -eq $expected) { Say "Model SHA-256 matches reports\onnx_verification.json" Green }
        else { Say "Model SHA-256 differs from reports ($sha)" Yellow }
    } else { Write-Host "Model SHA-256: $sha" }
    Write-Host "Backend venv : $(if (Test-Path $VenvPy) { 'ready' } else { 'not created (option 2)' })"
    Write-Host "node_modules : $(if (Test-Path (Join-Path $FrontendDir 'node_modules')) { 'ready' } else { 'not installed (option 3)' })"
}

function Setup-Backend {
    Say "`n=== Backend setup ==="
    if (-not (Test-Path $VenvPy)) {
        Push-Location $BackendDir
        try { Invoke-SystemPython -m venv .venv } finally { Pop-Location }
    }
    & $VenvPy -m pip install --upgrade pip
    & $VenvPy -m pip install -r (Join-Path $BackendDir "requirements.txt")
    Say "Backend dependencies installed." Green
}

function Setup-Frontend {
    Say "`n=== Frontend setup ==="
    Push-Location $FrontendDir
    try { npm install } finally { Pop-Location }
    Say "Frontend dependencies installed." Green
}

function Test-Backend {
    if (-not (Test-Path $VenvPy)) { Say "Run option 2 first." Yellow; return }
    Push-Location $BackendDir
    try { & $VenvPy -m pytest -v } finally { Pop-Location }
}

function Start-Backend {
    if (-not (Test-Path $VenvPy)) { Say "Run option 2 first." Yellow; return }
    $cmd = "`$host.UI.RawUI.WindowTitle='Seatbelt API :$BackendPort'; .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port $BackendPort --reload"
    Start-Process powershell -WorkingDirectory $BackendDir -ArgumentList @("-NoExit", "-Command", $cmd)
    Say "Backend starting in a new window. API docs: $ApiUrl/docs" Green
}

function Start-Frontend {
    if (-not (Test-Path (Join-Path $FrontendDir "node_modules"))) { Say "Run option 3 first." Yellow; return }
    $cmd = "`$host.UI.RawUI.WindowTitle='Seatbelt UI :5173'; `$env:VITE_BACKEND_URL='$ApiUrl'; npm run dev"
    Start-Process powershell -WorkingDirectory $FrontendDir -ArgumentList @("-NoExit", "-Command", $cmd)
    Say "Frontend starting in a new window: $FrontendUrl" Green
}

function Wait-Api([int]$seconds = 40) {
    for ($i = 0; $i -lt $seconds; $i++) {
        try { return Invoke-RestMethod "$ApiUrl/api/health" -TimeoutSec 2 } catch { Start-Sleep -Seconds 1 }
    }
    return $null
}

function Show-Health {
    Say "`n=== Health ==="
    try {
        $h = Invoke-RestMethod "$ApiUrl/api/health" -TimeoutSec 5
        $h | Format-List
        if ($h.model_loaded) {
            $m = Invoke-RestMethod "$ApiUrl/api/model" -TimeoutSec 5
            Write-Host "Model      : $($m.architecture)"
            Write-Host "Classes    : $(($m.classes.PSObject.Properties | ForEach-Object { $_.Value }) -join ', ')"
            Write-Host "SHA match  : $($m.sha256_matches_report)"
            Write-Host "Val  mAP50 : $($m.validation_metrics.map50)"
            Write-Host "Test mAP50 : $($m.test_metrics.map50)  ($($m.test_metrics.protocol))"
        }
    } catch { Say "API not reachable at $ApiUrl. Start it with option 5." Red }
}

function Invoke-SamplePredict {
    $default = Get-ChildItem (Join-Path $Root "assets\examples") -Filter "test_prediction_*.jpg" -ErrorAction SilentlyContinue | Select-Object -First 1
    $prompt = "Image path" + $(if ($default) { " [Enter = $($default.Name)]" } else { "" })
    $path = Read-Host $prompt
    if ([string]::IsNullOrWhiteSpace($path)) {
        if (-not $default) { Say "No image given." Yellow; return }
        $path = $default.FullName
    }
    $path = $path.Trim('"')
    if (-not (Test-Path $path)) { Say "File not found: $path" Red; return }
    $conf = Read-Host "Confidence threshold [Enter = 0.25]"
    if (-not $conf) { $conf = "0.25" }
    $ext = [IO.Path]::GetExtension($path).ToLower()
    $mime = @{ ".jpg" = "image/jpeg"; ".jpeg" = "image/jpeg"; ".png" = "image/png"; ".webp" = "image/webp" }[$ext]
    if (-not $mime) { Say "Use .jpg, .png or .webp" Red; return }
    $raw = curl.exe -s -F "file=@$path;type=$mime" "$ApiUrl/api/predict?conf=$conf"
    if (-not $raw) { Say "No response. Is the backend running?" Red; return }
    $r = $raw | ConvertFrom-Json
    if ($r.detail) { Say "API error: $($r.detail)" Red; return }
    $color = if ($r.verdict -eq "no_seatbelt") { "Red" } elseif ($r.verdict -eq "seatbelt") { "Green" } else { "Yellow" }
    Say "Verdict: $($r.verdict)" $color
    $r.detections | ForEach-Object {
        [pscustomobject]@{ class = $_.class_name; confidence = $_.confidence; x1 = $_.box.x1; y1 = $_.box.y1; x2 = $_.box.x2; y2 = $_.box.y2 }
    } | Format-Table -AutoSize
    Write-Host "Total time: $($r.timing_ms.total_ms) ms"
}

function Build-Frontend {
    Push-Location $FrontendDir
    try { npm run build } finally { Pop-Location }
}

do {
    Clear-Host
    Say "Seatbelt Check Demo  |  $Root" White
    Write-Host @"

  1  Check prerequisites and model hash
  2  Set up backend (venv + pip install)
  3  Set up frontend (npm install)
  4  Run backend tests (pytest)
  5  Start backend   ($ApiUrl)
  6  Start frontend  ($FrontendUrl)
  7  Start everything and open the browser
  8  API health and model info
  9  Check one image from the terminal
 10  Build frontend for production
  0  Exit
"@
    $choice = Read-Host "Choose"
    try {
        switch ($choice) {
            "1"  { Test-Prereqs; Pause-Menu }
            "2"  { Setup-Backend; Pause-Menu }
            "3"  { Setup-Frontend; Pause-Menu }
            "4"  { Test-Backend; Pause-Menu }
            "5"  { Start-Backend; Pause-Menu }
            "6"  { Start-Frontend; Pause-Menu }
            "7"  {
                Start-Backend
                Say "Waiting for the API..."
                if (Wait-Api) { Say "API is up." Green } else { Say "API did not answer within 40 s; check the backend window." Yellow }
                Start-Frontend
                Start-Sleep -Seconds 4
                Start-Process $FrontendUrl
                Pause-Menu
            }
            "8"  { Show-Health; Pause-Menu }
            "9"  { Invoke-SamplePredict; Pause-Menu }
            "10" { Build-Frontend; Pause-Menu }
            "0"  { Say "Bye." }
            default { Say "Unknown option: $choice" Yellow; Start-Sleep -Seconds 1 }
        }
    } catch { Say "Error: $($_.Exception.Message)" Red; Pause-Menu }
} while ($choice -ne "0")
