# Stop and remove the app containers (Windows).
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
docker compose down
Write-Host "Stopped."
