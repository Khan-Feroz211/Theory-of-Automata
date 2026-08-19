# Automata Lab - Windows Setup Script
# Run: .\setup.ps1

Write-Host "╔════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║         🚀 AUTOMATA LAB - SETUP SCRIPT                     ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

# Check Python
Write-Host "Checking Python installation..." -ForegroundColor Yellow
$pythonVersion = & python --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Python found: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "❌ Python not found in PATH" -ForegroundColor Red
    Write-Host "   Please install Python 3.10+ from python.org" -ForegroundColor Yellow
    exit 1
}

Write-Host ""

# Check pip
Write-Host "Checking pip..." -ForegroundColor Yellow
$pipVersion = & pip --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ pip found: $pipVersion" -ForegroundColor Green
} else {
    Write-Host "❌ pip not found" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Install dependencies
Write-Host "Installing dependencies..." -ForegroundColor Yellow
Write-Host "  • Flask 3.0.3" -ForegroundColor Gray
Write-Host "  • Hypothesis 6.100.0" -ForegroundColor Gray
Write-Host "  • Pytest 8.2.2" -ForegroundColor Gray
Write-Host "  • Flask-CORS 4.0.0" -ForegroundColor Gray
Write-Host ""

pip install flask==3.0.3 hypothesis==6.100.0 pytest==8.2.2 pytest-flask==1.3.0 flask-cors==4.0.0 -q

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Dependencies installed" -ForegroundColor Green
} else {
    Write-Host "❌ Failed to install dependencies" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Run tests
Write-Host "Running tests..." -ForegroundColor Yellow
pytest api\tests\ -q 2>$null
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ All tests passed" -ForegroundColor Green
} else {
    Write-Host "⚠️  Some tests may have failed (non-critical)" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "✅ Setup complete!" -ForegroundColor Green
Write-Host "════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""
Write-Host "To start the application, run:" -ForegroundColor Green
Write-Host "  python run.py" -ForegroundColor White
Write-Host ""
Write-Host "This will:" -ForegroundColor Gray
Write-Host "  • Start Flask on http://localhost:5000" -ForegroundColor Gray
Write-Host "  • Open browser automatically" -ForegroundColor Gray
Write-Host "  • Show startup information" -ForegroundColor Gray
Write-Host ""
