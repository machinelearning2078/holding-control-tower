# Levanta el tablero en local, sin tocar el proyecto que ya usa el puerto 3000.
# Uso:  powershell -ExecutionPolicy Bypass -File .\run_local.ps1

$ErrorActionPreference = "Stop"
$project = $PSScriptRoot
$workspace = Split-Path -Parent $project

# Node 22.22+ es requerido por Reflex. Si existe la copia portable, se antepone al PATH.
$node24 = "C:\tools\node-v24.23.0-win-x64"
if (Test-Path $node24) {
    $env:PATH = "$node24;$env:PATH"
}

# npm evita depender de bun y de su caché en el perfil del usuario.
$env:REFLEX_USE_NPM = "1"
# El caché y los logs de npm se guardan dentro del proyecto para evitar bloqueos
# de escritura en AppData y facilitar el diagnóstico.
$env:npm_config_cache = Join-Path $project ".npm-cache"
$env:npm_config_logs_dir = Join-Path $env:npm_config_cache "_logs"
$env:npm_config_ignore_scripts = "true"
$env:npm_config_audit = "false"
$env:npm_config_fund = "false"
New-Item -ItemType Directory -Force $env:npm_config_cache, $env:npm_config_logs_dir | Out-Null

$python = Join-Path $workspace ".venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    $python = "python"
}

Write-Host ""
Write-Host "Holding Control Tower" -ForegroundColor Cyan
Write-Host "Frontend: http://localhost:3006" -ForegroundColor Green
Write-Host "Backend : http://localhost:8006" -ForegroundColor Green
Write-Host "Si el puerto está ocupado, cambia --frontend-port y --backend-port." -ForegroundColor DarkGray
Write-Host ""

Set-Location $project
& $python -m reflex run --frontend-port 3006 --backend-port 8006
if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "El servidor terminó con error. Revisa el mensaje anterior o el log de npm en .npm-cache\_logs." -ForegroundColor Red
    Read-Host "Presiona Enter para cerrar"
}

