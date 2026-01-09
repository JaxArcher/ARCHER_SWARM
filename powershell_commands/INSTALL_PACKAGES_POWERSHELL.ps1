<#
ARCHER PowerShell Package Installer
Installs all required Python packages
#>

Write-Host "========================================"
Write-Host "ARCHER PowerShell Package Installer"
Write-Host "========================================"
Write-Host ""

# Navigate to ARCHER directory
Set-Location "D:\ARCHER_SWARM"

Write-Host "Installing missing packages..."
Write-Host ""

# Install packages using pip
$packages = @("requests", "aiohttp", "soundfile", "numpy")

foreach ($package in $packages) {
    try {
        Write-Host "Installing $package..."
        & .venv-windows\Scripts\python.exe -m pip install $package
        Write-Host "✅ $package installed successfully"
    } catch {
        Write-Host "❌ Failed to install $package : $_"
    }
    Write-Host ""
}

Write-Host "🎉 Package installation complete!"
Write-Host ""
Write-Host "You can now run:"
Write-Host "  python FIX_422_ERROR.py"
Write-Host "  python gui_main.py"
Write-Host ""

# Test the installation
try {
    Write-Host "Testing package imports..."
    $testCode = @"
import requests
import aiohttp
import soundfile
import numpy
print("✅ All packages imported successfully!")
"@
    
    $result = & .venv-windows\Scripts\python.exe -c $testCode
    Write-Host $result
} catch {
    Write-Host "❌ Package test failed: $_"
}

Write-Host ""
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")