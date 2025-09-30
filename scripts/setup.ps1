param(
    [string]$PythonPath = "python"
)

Write-Host "[Setup] Creating backend venv..."
& $PythonPath -m venv ..\backend\.venv

Write-Host "[Setup] Installing backend dependencies..."
& ..\backend\.venv\Scripts\python -m pip install --upgrade pip setuptools wheel
& ..\backend\.venv\Scripts\python -m pip install -r ..\backend\requirements.txt

Write-Host "[Setup] Installing frontend dependencies..."
& npm install -g pnpm
& pnpm install

Write-Host "[Setup] Done. Use run.ps1 to start both services."

