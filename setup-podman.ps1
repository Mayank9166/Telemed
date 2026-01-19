# Podman Setup Script for Windows
Write-Host "Podman Setup for Telemedicine App" -ForegroundColor Green
Write-Host "===================================" -ForegroundColor Green
Write-Host ""

# Check if Podman is installed
try {
    $podmanVersion = podman --version 2>$null
    Write-Host " Podman installed: $podmanVersion" -ForegroundColor Green
}
catch {
    Write-Host "ERROR: Podman is not installed!" -ForegroundColor Red
    Write-Host "Install from: https://podman-desktop.io/downloads" -ForegroundColor Yellow
    exit 1
}

# Check if podman machine exists
Write-Host "Checking Podman machine..." -ForegroundColor Yellow
$machineList = podman machine list 2>&1
if ($machineList -match "podman-machine-default") {
    Write-Host " Podman machine exists" -ForegroundColor Green
    
    # Check if machine is running
    if ($machineList -match "Currently running") {
        Write-Host " Podman machine is running" -ForegroundColor Green
    }
    else {
        Write-Host "Starting Podman machine..." -ForegroundColor Yellow
        podman machine start
    }
}
else {
    Write-Host "Creating Podman machine..." -ForegroundColor Yellow
    podman machine init
    podman machine start
}

# Set default connection
Write-Host ""
Write-Host "Setting default connection..." -ForegroundColor Yellow
podman system connection default podman-machine-default

# Verify connection
Write-Host ""
Write-Host "Testing connection..." -ForegroundColor Yellow
$testResult = podman ps 2>&1
if ($testResult -notmatch "Error") {
    Write-Host " Podman is working correctly!" -ForegroundColor Green
}
else {
    Write-Host " Warning: Connection test failed" -ForegroundColor Yellow
    Write-Host "Try running: podman machine stop && podman machine start" -ForegroundColor Yellow
}

# Check for podman-compose
Write-Host ""
Write-Host "Checking podman-compose..." -ForegroundColor Yellow
try {
    $composeVersion = podman-compose --version 2>$null
    Write-Host " podman-compose installed: $composeVersion" -ForegroundColor Green
}
catch {
    Write-Host " podman-compose not found" -ForegroundColor Yellow
    Write-Host "Installing podman-compose..." -ForegroundColor Yellow
    pip install podman-compose
}

Write-Host ""
Write-Host "===================================" -ForegroundColor Green
Write-Host "Setup complete! You can now run:" -ForegroundColor Green
Write-Host "  podman-compose up --build" -ForegroundColor Cyan
Write-Host "or" -ForegroundColor Green
Write-Host "  make dev" -ForegroundColor Cyan
Write-Host ""
