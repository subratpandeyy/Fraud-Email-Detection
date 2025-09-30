Write-Host "[Run] Starting backend..."
Start-Process -WindowStyle Hidden powershell -ArgumentList "-NoProfile -Command `"cd ..\\backend; ..\\backend\\.venv\\Scripts\\python main.py`""

Start-Sleep -Seconds 5

Write-Host "[Run] Checking backend health..."
try {
    $r = Invoke-WebRequest -UseBasicParsing http://localhost:8000/health -TimeoutSec 10
    if ($r.StatusCode -ne 200) { throw "Backend health check failed with status $($r.StatusCode)" }
    Write-Host "[Run] Backend healthy."
} catch {
    Write-Error "[Run] Backend not healthy: $_"; exit 1
}

Write-Host "[Run] Starting frontend dev server..."
Start-Process -WindowStyle Hidden powershell -ArgumentList "-NoProfile -Command `"pnpm dev`""

Write-Host "[Run] Frontend starting at http://localhost:8080"

