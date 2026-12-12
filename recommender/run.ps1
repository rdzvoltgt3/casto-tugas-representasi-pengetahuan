# One command local demo on Windows PowerShell:  .\run.ps1   (add -Test to run the tests first)
param([switch]$Test)
Set-Location $PSScriptRoot
if (-not (Test-Path .venv)) { python -m venv .venv }
.\.venv\Scripts\pip.exe install -q -r requirements-dev.txt
if (Test-Path .env) { Get-Content .env | Where-Object { $_ -match '^\s*[A-Z_]+=' } | ForEach-Object { $k,$v = $_ -split '=',2; $v = ($v -split '#')[0].Trim(); [Environment]::SetEnvironmentVariable($k.Trim(), $v) } }
if ($Test) { .\.venv\Scripts\python.exe -m pytest -q tests }
$port = if ($env:PORT) { $env:PORT } else { 8000 }
Write-Host "Buka http://127.0.0.1:$port"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port $port
