# 🔄 USB Device Reset Guide for Windows

**Updated: November 2025**

This guide provides multiple methods to reset USB devices when `devcon` is not available.

## 🔍 **Method 1: Using Device Manager (Easiest)**

### **Step-by-Step Instructions:**

1. **Open Device Manager:**
   - Press `Win + X` and select **Device Manager**
   - OR press `Win + R`, type `devmgmt.msc`, press Enter

2. **Find USB Devices:**
   - Expand **Universal Serial Bus controllers**
   - Look for your webcam under **Cameras** or **Imaging devices**

3. **Reset USB Root Hubs:**
   - Right-click each **USB Root Hub** → **Disable device**
   - Right-click each → **Enable device**
   - This resets the USB subsystem

4. **Uninstall and Reinstall Webcam:**
   - Right-click your webcam → **Uninstall device**
   - Check "Delete the driver software for this device"
   - Click **Uninstall**
   - **Restart computer** - Windows will reinstall drivers automatically

## 💻 **Method 2: Using PowerShell (No Admin Required)**

### **Reset All USB Devices:**
```powershell
# Open PowerShell as Administrator
# Run these commands one by one:

# Get all USB devices
$usbDevices = Get-PnpDevice | Where-Object { $_.Class -eq "USB" }

# Disable each USB device
foreach ($device in $usbDevices) {
    Write-Host "Disabling: $($device.FriendlyName)"
    $device | Disable-PnpDevice -Confirm:$false
}

# Wait 5 seconds
Start-Sleep -Seconds 5

# Enable each USB device
foreach ($device in $usbDevices) {
    Write-Host "Enabling: $($device.FriendlyName)"
    $device | Enable-PnpDevice -Confirm:$false
}

Write-Host "USB reset complete!"
```

### **Reset Specific USB Device:**
```powershell
# Find your webcam device ID
Get-PnpDevice | Where-Object { $_.FriendlyName -like "*camera*" } | Select-Object InstanceId, FriendlyName

# Reset specific device (replace with your InstanceId)
Get-PnpDevice -InstanceId "USB\VID_046D&PID_0825\5&12345678&0&1" | Disable-PnpDevice -Confirm:$false
Start-Sleep -Seconds 2
Get-PnpDevice -InstanceId "USB\VID_046D&PID_0825\5&12345678&0&1" | Enable-PnpDevice -Confirm:$false
```

## 🔧 **Method 3: Using USBDeview (Free Tool)**

### **Step-by-Step:**

1. **Download USBDeview:**
   - Download from: https://www.nirsoft.net/utils/usb_devices_view.html
   - No installation required (portable tool)

2. **Run USBDeview:**
   - Open `USBDeview.exe` as Administrator

3. **Find Your Webcam:**
   - Look for your webcam in the list
   - Note the device name and status

4. **Reset USB Device:**
   - Right-click your webcam → **Disable Selected Devices**
   - Wait 5 seconds
   - Right-click → **Enable Selected Devices**

5. **Alternative: Uninstall Device:**
   - Right-click → **Uninstall Selected Devices**
   - Unplug and replug USB device
   - Windows will reinstall drivers

## 🔄 **Method 4: Using Windows USB Troubleshooter**

### **Built-in Windows Tool:**

1. **Open Settings:**
   - Press `Win + I` → **Update & Security** → **Troubleshoot**

2. **Run Hardware Troubleshooter:**
   - Click **Additional troubleshooters**
   - Select **Hardware and Devices**
   - Click **Run the troubleshooter**

3. **Follow Prompts:**
   - Windows will detect and fix USB issues automatically

## 📋 **Method 5: Manual Driver Reinstallation**

### **Complete Driver Reset:**

1. **Download Latest Drivers:**
   - Identify your webcam model
   - Visit manufacturer website (Logitech, Microsoft, etc.)
   - Download latest drivers

2. **Uninstall Current Drivers:**
   - Open Device Manager
   - Right-click webcam → **Uninstall device**
   - Check "Delete the driver software"
   - Click **Uninstall**

3. **Install New Drivers:**
   - Run the downloaded driver installer
   - Follow installation prompts
   - Restart computer

## 🎯 **Method 6: Using Command Prompt (Alternative)**

### **Reset USB via Command Prompt:**
```cmd
@echo off
:: USB Reset Script
:: Run as Administrator

setlocal enabledelayedexpansion

:: Find USB devices
for /f "tokens=*" %%a in ('wmic path Win32_PnPEntity where "Caption like '%USB%'" get DeviceID /format:list') do (
    set "device=%%a"
    if defined device (
        echo Resetting: !device!
        wmic path Win32_PnPEntity where "DeviceID='!device!'" call disable
        timeout /t 2 >nul
        wmic path Win32_PnPEntity where "DeviceID='!device!'" call enable
    )
)

echo USB reset complete!
pause
```

Save as `usb_reset.bat` and run as Administrator.

## 🆘 **Troubleshooting Tips**

### **If USB Reset Doesn't Work:**

1. **Try Different USB Ports:**
   - Use USB 2.0 ports (usually black) instead of USB 3.0 (blue)
   - Try ports on different USB controllers

2. **Check Power Management:**
   - Open Device Manager
   - Expand **Universal Serial Bus controllers**
   - Right-click each **USB Root Hub** → **Properties** → **Power Management**
   - Uncheck "Allow the computer to turn off this device to save power"

3. **Test on Another Computer:**
   - Verify webcam works on another system
   - Eliminates hardware failure possibility

4. **Check BIOS/UEFI Settings:**
   - Ensure USB ports are enabled in BIOS
   - Check for USB legacy support options

## 📚 **Additional Resources**

- **USBDeview**: https://www.nirsoft.net/utils/usb_devices_view.html
- **Windows USB Troubleshooter**: Built into Windows Settings
- **Device Manager**: `devmgmt.msc`
- **PowerShell Documentation**: https://docs.microsoft.com/en-us/powershell/

## 🎯 **Recommended Workflow**

1. **Try Device Manager reset first** (easiest method)
2. **Use PowerShell script** if Device Manager fails
3. **Try USBDeview tool** for more control
4. **Run Windows troubleshooter** for automated fixes
5. **Manual driver reinstall** as last resort

**Remember**: Always restart your computer after USB changes to ensure proper driver initialization.