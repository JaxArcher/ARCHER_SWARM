@echo off
:: ARCHER SWARM 2.0 - Market Data Refresh Script
:: Forces immediate market data update for Module 10

echo ========================================
echo Market Data Refresh
 echo ========================================
echo.

:: Check if ARCHER is running
docker-compose ps | findstr "archer-backend"
if errorlevel 1 (
    echo ❌ ARCHER services not running
    echo Start ARCHER first with: docker-compose up -d
    goto end
)

echo [1/3] Triggering market data update...
curl -X POST http://localhost:8000/admin/refresh-market-data
if errorlevel 1 (
    echo ❌ Failed to trigger market update
    goto error
)
echo ✅ Market update triggered

:: Wait for update to complete
echo.
echo [2/3] Waiting for update completion... 
ping -n 3 127.0.0.1 >nul

echo [3/3] Verifying market data...
curl -s http://localhost:8000/api/market/snapshot | python -c "
import sys, json, datetime
data = json.load(sys.stdin)
if 'timestamp' in data:
    timestamp = datetime.datetime.fromisoformat(data['timestamp'].replace('Z', '+00:00'))
    print(f'✅ Market data updated: {timestamp.strftime("%Y-%m-%d %H:%M:%S")}')
    print(f'   SPY: ${data.get("spy_price", "N/A")}')
    print(f'   QQQ: ${data.get("qqq_price", "N/A")}')
    print(f'   VIX: {data.get("vix_level", "N/A")}')
else:
    print('⚠️  Market data format unexpected')
    sys.exit(1)
"
if errorlevel 1 (
    echo ⚠️  Market data verification failed
    goto error
)

echo.
echo ========================================
echo Market Data Refresh Complete!
echo ========================================
echo.
echo Market data has been successfully refreshed.
echo All market indicators are now up-to-date.
goto end

:error
echo.
echo ❌ Market data refresh failed!
echo Check logs for details: docker-compose logs archer-backend

:end
pause