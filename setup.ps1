# J.A.R.V.I.S — one-time Windows setup.
# Creates .venv, upgrades pip, installs CUDA-enabled PyTorch and requirements.
#
# Usage:
#   powershell -ExecutionPolicy Bypass -File .\setup.ps1

$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $python)) {
    Write-Host "Creating virtual environment (.venv)..."
    python -m venv .venv
}

Write-Host "Upgrading pip..."
& $python -m pip install --upgrade pip

Write-Host "Installing PyTorch with CUDA 12.6 wheels..."
& $python -m pip install torch --index-url https://download.pytorch.org/whl/cu126

Write-Host "Installing project requirements..."
& $python -m pip install -r requirements.txt

Write-Host ""
Write-Host "Setup complete."
Write-Host "Install espeak-ng before the first run: https://github.com/espeak-ng/espeak-ng/releases"
Write-Host "Then start Jarvis with: .\run.ps1"
