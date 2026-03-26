@echo off
REM ============================================================================
REM AUTO EMPLOYEE - Continuous Monitoring Mode
REM ============================================================================
REM 
REM This script continuously monitors Drop/ and Inbox/ folders
REM and automatically processes new files.
REM
REM USAGE:
REM   auto-employee-watch.bat [interval_seconds]
REM
REM EXAMPLES:
REM   auto-employee-watch.bat          - Check every 60 seconds
REM   auto-employee-watch.bat 30       - Check every 30 seconds
REM   auto-employee-watch.bat 300      - Check every 5 minutes
REM
REM Press Ctrl+C to stop monitoring
REM ============================================================================

cd /d "%~dp0"

set INTERVAL=%1
if "%INTERVAL%"=="" set INTERVAL=60

echo ============================================================================
echo AUTO EMPLOYEE - Continuous Monitoring
echo ============================================================================
echo.
echo Monitoring Drop/ and Inbox/ folders...
echo Check interval: %INTERVAL% seconds
echo.
echo Press Ctrl+C to stop
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found!
    pause
    exit /b 1
)

REM Run continuous monitoring
python scripts\auto_employee.py --watch -i %INTERVAL%
