# Setup veloce per il repo Taskmanager API (Python) su Windows.
# Crea il virtual env, installa le dipendenze, copia local.settings.json se manca.

$ErrorActionPreference = "Stop"

Write-Host ">> Creazione virtual environment .venv ..." -ForegroundColor Cyan
python -m venv .venv

Write-Host ">> Attivazione venv ..." -ForegroundColor Cyan
& .\.venv\Scripts\Activate.ps1

Write-Host ">> Upgrade pip ..." -ForegroundColor Cyan
pip install --quiet --upgrade pip

Write-Host ">> Installazione dipendenze ..." -ForegroundColor Cyan
pip install --quiet -r requirements.txt
pip install --quiet pytest pytest-cov ruff

if (-not (Test-Path local.settings.json)) {
    Copy-Item local.settings.json.example local.settings.json
    Write-Host ">> Creato local.settings.json" -ForegroundColor Green
}

Write-Host ""
Write-Host "Setup completato." -ForegroundColor Green
Write-Host ""
Write-Host "Per attivare il venv:    .\.venv\Scripts\Activate.ps1"
Write-Host "Per lanciare i test:     pytest --cov=. --cov-fail-under=70"
Write-Host "Per avviare la Function: func start"
