@echo off
:: ARCHER SWARM 2.0 - Investment Agent Restart Script
:: Restarts the Investment & Markets Agent service

echo ========================================
echo Investment Agent Restart
 echo ========================================
echo.

:: Check if ARCHER is running
docker-compose ps | findstr "archer-backend"
if errorlevel 1 (
    echo ❌ ARCHER services not running
    echo Start ARCHER first with: docker-compose up -d
    goto end
)

echo [1/3] Stopping Investment Agent...
docker-compose exec archer-backend python -c "
from src.agents.investment_markets_agent import investment_agent
if hasattr(investment_agent, 'stop_monitoring'):
    investment_agent.stop_monitoring()
    print('✅ Investment agent monitoring stopped')
else:
    print('⚠️  Investment agent not initialized')
"

:: Restart the backend service
echo.
echo [2/3] Restarting backend service...
docker-compose restart archer-backend
if errorlevel 1 (
    echo ❌ Failed to restart backend service
    goto error
)
echo ✅ Backend service restarted

:: Wait for service to initialize
echo.
echo [3/3] Waiting for initialization... 
ping -n 5 127.0.0.1 >nul

echo Verifying Investment Agent...
curl -s http://localhost:8000/health | python -c "
import sys, json
data = json.load(sys.stdin)
if 'investment_agent' in data['services'] and data['services']['investment_agent'] == 'ok':
    print('✅ Investment Agent is healthy')
else:
    print('⚠️  Investment Agent status unknown')
    sys.exit(1)
"
if errorlevel 1 (
    echo ⚠️  Investment Agent verification failed
    echo Check logs for details: docker-compose logs archer-backend
)

echo.
echo ========================================
echo Investment Agent Restart Complete!
echo ========================================
echo.
echo The Investment & Markets Agent has been restarted.
echo Market data updates will resume automatically.
goto end

:error
echo.
echo ❌ Restart failed!
echo Check docker logs for details.

:end
pause