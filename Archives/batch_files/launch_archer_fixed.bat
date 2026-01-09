@echo off
cd /d "D:\ARCHER_SWARM"

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Apply compatibility fixes and launch ARCHER
python -c "import src.compatibility; import src.main; print('ARCHER launched successfully!')"

pause