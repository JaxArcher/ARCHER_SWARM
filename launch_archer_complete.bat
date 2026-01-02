@echo off
cd /d D:\ARCHER_SWARM

echo Starting Docker services...
docker-compose up -d
docker start chatterbox

echo Waiting for services...
timeout /t 10 /nobreak

echo Launching ARCHER GUI...
.venv\Scripts\python.exe archer_desktop_gui.py
