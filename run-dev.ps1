<#
Run development servers for this workspace.

What it does:
- Starts Django dev server in a new PowerShell window
- Starts PMB FastAPI (uvicorn) in a new PowerShell window
- Opens default browser to Django app and Swagger UI

Usage:
  .\\.venv\\Scripts\\Activate.ps1
  .\\run-dev.ps1
#>

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition

# Path to virtualenv activate script (relative to repo root)
$venvActivate = Join-Path $scriptDir "\.venv\Scripts\Activate.ps1"

if (Test-Path $venvActivate) {
    $activateCmd = "& '$venvActivate'"
} else {
    $activateCmd = ""
}

# Start Django dev server in new window
$djangoCmd = "$activateCmd; python manage.py runserver 127.0.0.1:8000"
Start-Process -FilePath "powershell" -ArgumentList "-NoExit","-Command",$djangoCmd -WindowStyle Normal

# Start uvicorn for PMB API in new window
$pmbCmd = "$activateCmd; python -m uvicorn pmb.api:app --host 127.0.0.1 --port 8001 --reload"
Start-Process -FilePath "powershell" -ArgumentList "-NoExit","-Command",$pmbCmd -WindowStyle Normal

# Open browser tabs (default browser)
Start-Process "explorer.exe" "http://127.0.0.1:8000"
Start-Process "explorer.exe" "http://127.0.0.1:8001/docs"

Write-Host "Started dev servers (Django:8000, PMB:8001)." -ForegroundColor Green
# Menjalankan Django server (port 8000)
$djangoServer = Start-Process -FilePath "python" -ArgumentList "manage.py runserver 8000" -WindowStyle Normal -PassThru

# Menjalankan FastAPI server (port 8001)
$fastAPIServer = Start-Process -FilePath "python" -ArgumentList "-m uvicorn pmb.api:app --reload --port 8001" -WindowStyle Normal -PassThru

# Membuka browser ke halaman admin Django dan Swagger UI
Start-Process "chrome" "http://localhost:8000/admin/"
Start-Sleep -Seconds 2
Start-Process "chrome" "http://localhost:8001/docs"

Write-Host "Server Development berjalan..."
Write-Host "Django Admin: http://localhost:8000/admin/"
Write-Host "PMB API Swagger: http://localhost:8001/docs"

# Menunggu input dari user untuk menghentikan server
Write-Host "`nTekan ENTER untuk menghentikan server..." -NoNewLine
$null = $Host.UI.RawUI.ReadKey('NoEcho,IncludeKeyDown')

# Menghentikan kedua server
Stop-Process -Id $djangoServer.Id -Force
Stop-Process -Id $fastAPIServer.Id -Force