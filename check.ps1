# Run the same checks as CI: compile, lint and unit tests.
# Usage: .\check.ps1

Set-Location -Path $PSScriptRoot

$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    Write-Error "Virtual environment not found. Run .\setup.ps1 first."
    exit 1
}

# unittest writes progress to stderr; treat native exit codes as the source of truth.
& $python -m py_compile jarvis.py hud.py doctor.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

& $python -m ruff --version *> $null
if ($LASTEXITCODE -ne 0) {
    Write-Host "ruff is not installed. Run: .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt"
    exit 1
}

& $python -m ruff check .
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

& $python -m unittest discover -s tests -v
exit $LASTEXITCODE
