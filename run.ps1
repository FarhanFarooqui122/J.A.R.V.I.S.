# J.A.R.V.I.S — launch helper.
# Runs jarvis.py from the project virtual environment and forwards arguments.
#
# Usage:
#   .\run.ps1                 # voice mode ("Hey Jarvis")
#   .\run.ps1 --text          # type commands instead
#   .\run.ps1 --no-hud        # start without the HUD window

$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    Write-Error "Virtual environment not found. Run .\setup.ps1 first."
    exit 1
}

& $python jarvis.py @args
exit $LASTEXITCODE
