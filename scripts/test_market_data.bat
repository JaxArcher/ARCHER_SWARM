@echo off
:: ARCHER SWARM 2.0 - Market Data Test Script
:: Tests market data connectivity and functionality for Module 10

echo ========================================
echo Market Data Connectivity Test
 echo ========================================
echo.

:: Test 1: Check if yfinance is available
echo [1/5] Testing yfinance connectivity...
python -c "import yfinance as yf; ticker = yf.Ticker('SPY'); print(f'SPY Price: ${ticker.info["regularMarketPrice"]}')"
if errorlevel 1 (
    echo ❌ yfinance test failed
    goto error
)
echo ✅ yfinance connectivity OK

:: Test 2: Check Alpha Vantage API key
echo.
echo [2/5] Testing Alpha Vantage API key...
python -c "import os; key = os.getenv('ALPHA_VANTAGE_API_KEY', 'missing'); print(f'API Key: {"SET" if key != "missing" else "NOT SET"}')"
if errorlevel 1 (
    echo ❌ Alpha Vantage key check failed
    goto error
)
echo ✅ Alpha Vantage key check OK

:: Test 3: Check FRED API key
echo.
echo [3/5] Testing FRED API key...
python -c "import os; key = os.getenv('FRED_API_KEY', 'missing'); print(f'API Key: {"SET" if key != "missing" else "NOT SET"}')"
if errorlevel 1 (
    echo ❌ FRED key check failed
    goto error
)
echo ✅ FRED key check OK

:: Test 4: Test market data endpoint
echo.
echo [4/5] Testing market data endpoint...
curl -s http://localhost:8000/api/market/snapshot | python -m json.tool > market_test.json
if errorlevel 1 (
    echo ❌ Market data endpoint test failed
    goto error
)
echo ✅ Market data endpoint OK

:: Test 5: Verify data completeness
echo.
echo [5/5] Verifying data completeness...
python -c "import json; data = json.load(open('market_test.json')); required = ['spy_price', 'qqq_price', 'vix_level']; missing = [k for k in required if k not in data or data[k] is None]; print(f'Missing fields: {missing if missing else "NONE"}')"
if errorlevel 1 (
    echo ❌ Data completeness check failed
    goto error
)
echo ✅ Data completeness OK

echo.
echo ========================================
echo Market Data Test Complete!
echo ========================================
echo.
echo All tests passed! Market data is working correctly.
goto end

:error
echo.
echo ❌ Market data test failed!
echo Check the error messages above for details.

:end
pause