# Build and start the app (Windows). App served at http://localhost:8000
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
docker compose up --build -d
Write-Host "Started. Open http://localhost:8000"
