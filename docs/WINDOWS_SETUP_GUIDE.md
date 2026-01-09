# 🛠️ Windows Setup Guide for ARCHER

## 📋 Current Situation

The virtual environment was created on Linux, which uses `bin/` directory structure. Windows expects `Scripts/` directory. We need to set up a Windows-compatible environment.

---

## 🎯 Windows Setup Options

### Option 1: Create New Windows Virtual Environment (Recommended)

```powershell
# Navigate to project directory
cd D:\ARCHER_SWARM

# Create new Windows virtual environment
python -m venv .venv-windows

# Activate the new environment
.\.venv-windows\Scripts\Activate.ps1

# Install required packages
pip install PyQt6 aiohttp requests numpy

# Launch ARCHER
python gui_main.py
```

### Option 2: Use System Python Directly

```powershell
# Navigate to project directory
cd D:\ARCHER_SWARM

# Install packages system-wide (may require admin)
pip install PyQt6 aiohttp requests numpy

# Launch ARCHER
python gui_main.py
```

### Option 3: Use Existing Linux Environment (Not Recommended)

The Linux `.venv` won't work on Windows, but you can try:

```powershell
# Navigate to project directory
cd D:\ARCHER_SWARM

# Try using WSL or Linux subsystems
wsl bash -c "cd /mnt/d/ARCHER_SWARM && .venv/bin/python gui_main.py"
```

---

## 🔧 Detailed Windows Setup

### Step 1: Check Python Installation

```powershell
# Check if Python is installed
python --version

# If not installed, download from https://www.python.org/downloads/
# Make sure to check "Add Python to PATH" during installation
```

### Step 2: Create Windows Virtual Environment

```powershell
cd D:\ARCHER_SWARM
python -m venv .venv-windows
```

### Step 3: Activate Virtual Environment

```powershell
.\.venv-windows\Scripts\Activate.ps1
```

If you get execution policy errors:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv-windows\Scripts\Activate.ps1
```

### Step 4: Install Required Packages

```powershell
pip install PyQt6 aiohttp requests numpy
```

### Step 5: Test the Environment

```powershell
python --version
pip list
```

### Step 6: Launch ARCHER

```powershell
python gui_main.py
```

---

## 🧪 Alternative: Use Conda Environment

If you have Anaconda/Miniconda installed:

```powershell
# Create conda environment
conda create -n archer python=3.10

# Activate environment
conda activate archer

# Install packages
conda install pyqt pyside6 numpy requests
pip install aiohttp

# Launch ARCHER
python gui_main.py
```

---

## 📚 Windows-Specific Notes

### Virtual Environment Structure
- **Linux/Mac**: `.venv/bin/activate`
- **Windows**: `.venv\Scripts\Activate.ps1`

### Python Executables
- **Linux/Mac**: `.venv/bin/python`
- **Windows**: `.venv\Scripts\python.exe`

### Path Separators
- **Linux/Mac**: `/` (forward slash)
- **Windows**: `\` (backslash) or `/` (both work in most cases)

---

## 🆘 Troubleshooting

### If Python is not recognized:
```powershell
# Check Python installation
where python

# If not found, reinstall Python with "Add to PATH" option
```

### If pip install fails:
```powershell
# Try with --user flag
pip install --user PyQt6 aiohttp requests numpy

# Or upgrade pip first
python -m pip install --upgrade pip
```

### If PyQt6 installation is slow:
```powershell
# Install minimal dependencies first
pip install PyQt6 --only-binary :all:
```

---

## 🎉 Quick Windows Setup

```powershell
# 1. Create environment
cd D:\ARCHER_SWARM
python -m venv .venv-windows

# 2. Activate
.\.venv-windows\Scripts\Activate.ps1

# 3. Install packages
pip install PyQt6 aiohttp requests numpy

# 4. Launch
python gui_main.py
```

---

**Windows setup complete!** 🚀