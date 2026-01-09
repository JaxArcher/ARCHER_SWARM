@echo off
cd /d "D:\ARCHER_SWARM"
call venv\Scripts\activate.bat
set TF_ENABLE_ONEDNN_OPTS=0
echo Starting ARCHER...
python -c "import src.compatibility; from src.main import main; main()"
echo ARCHER exited.
pause
