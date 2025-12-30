<#
USB Reset Script for Windows
Resets all USB devices to fix webcam recognition issues

Usage:
1. Right-click this file
2. Select "Run with PowerShell"
3. Run as Administrator

Note: This script requires Administrator privileges
#>

# Check if running as Administrator
if (-NOT ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")) {
    Write-Host "❌ This script requires Administrator privileges" -ForegroundColor Red
    Write-Host "   Right-click and select 'Run as Administrator'" -ForegroundColor Red
    pause
    exit 1
}

Write-Host "🔄 USB Reset Script for ARCHER" -ForegroundColor Cyan
Write-Host "=" * 60 -ForegroundColor Cyan
Write-Host ""

# Get current date/time
$startTime = Get-Date
Write-Host "📅 Starting USB reset at: $startTime" -ForegroundColor Yellow
Write-Host ""

try {
    # Get all USB devices
    Write-Host "🔍 Finding USB devices..." -ForegroundColor Green
    $usbDevices = Get-PnpDevice | Where-Object { $_.Class -eq "USB" }
    
    if ($usbDevices.Count -eq 0) {
        Write-Host "⚠️  No USB devices found" -ForegroundColor Yellow
        Write-Host "   This might indicate a USB controller issue" -ForegroundColor Yellow
    } else {
        Write-Host "✅ Found $($usbDevices.Count) USB device(s)" -ForegroundColor Green
        Write-Host ""
        
        # List devices being reset
        Write-Host "📋 USB Devices to Reset:" -ForegroundColor Cyan
        foreach ($device in $usbDevices) {
            Write-Host "   - $($device.FriendlyName)" -ForegroundColor White
        }
        Write-Host ""
        
        # Confirm with user
        $confirm = Read-Host "📝 Reset all USB devices? (Y/N)"
        
        if ($confirm -eq "Y" -or $confirm -eq "y") {
            Write-Host ""
            Write-Host "🔄 Resetting USB devices..." -ForegroundColor Green
            
            # Disable all USB devices
            foreach ($device in $usbDevices) {
                Write-Host "   🔌 Disabling: $($device.FriendlyName)" -ForegroundColor Yellow
                $device | Disable-PnpDevice -Confirm:$false -ErrorAction SilentlyContinue
            }
            
            # Wait for devices to disable
            Write-Host "   ⏳ Waiting 5 seconds..." -ForegroundColor Yellow
            Start-Sleep -Seconds 5
            
            # Enable all USB devices
            foreach ($device in $usbDevices) {
                Write-Host "   🔌 Enabling: $($device.FriendlyName)" -ForegroundColor Green
                $device | Enable-PnpDevice -Confirm:$false -ErrorAction SilentlyContinue
            }
            
            Write-Host ""
            Write-Host "✅ USB reset complete!" -ForegroundColor Green
            
            # Check webcam specifically
            Write-Host ""
            Write-Host "🔍 Checking for webcam..." -ForegroundColor Green
            $webcam = Get-PnpDevice | Where-Object { 
                $_.FriendlyName -like "*camera*" -or 
                $_.FriendlyName -like "*webcam*" -or
                $_.Class -eq "Camera"
            }
            
            if ($webcam) {
                Write-Host "✅ Webcam found: $($webcam.FriendlyName)" -ForegroundColor Green
                Write-Host "   Status: $($webcam.Status)" -ForegroundColor Green
            } else {
                Write-Host "⚠️  No webcam detected" -ForegroundColor Yellow
                Write-Host "   Try unplugging and replugging your webcam" -ForegroundColor Yellow
            }
        } else {
            Write-Host ""
            Write-Host "🛑 USB reset cancelled" -ForegroundColor Yellow
        }
    }
    
    # Get end time
    $endTime = Get-Date
    $duration = ($endTime - $startTime).TotalSeconds
    
    Write-Host ""
    Write-Host "📅 USB reset completed in $($duration.ToString('0.0')) seconds" -ForegroundColor Cyan
    Write-Host "=" * 60 -ForegroundColor Cyan
    
    # Additional troubleshooting tips
    Write-Host ""
    Write-Host "💡 Additional Troubleshooting Tips:" -ForegroundColor Cyan
    Write-Host "   1. Try different USB ports (preferably USB 2.0)" -ForegroundColor White
    Write-Host "   2. Check Device Manager for any warnings" -ForegroundColor White
    Write-Host "   3. Update USB drivers from manufacturer website" -ForegroundColor White
    Write-Host "   4. Restart your computer after USB changes" -ForegroundColor White
    Write-Host ""
    
} catch {
    Write-Host ""
    Write-Host "❌ Error occurred: $_" -ForegroundColor Red
    Write-Host ""
    Write-Host "💡 Try these alternative methods:" -ForegroundColor Cyan
    Write-Host "   1. Use Device Manager to reset USB Root Hubs" -ForegroundColor White
    Write-Host "   2. Download USBDeview from https://www.nirsoft.net/utils/usb_devices_view.html" -ForegroundColor White
    Write-Host "   3. Run Windows Hardware Troubleshooter" -ForegroundColor White
}

Write-Host ""
Write-Host "📝 Press any key to exit..." -ForegroundColor Cyan
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")