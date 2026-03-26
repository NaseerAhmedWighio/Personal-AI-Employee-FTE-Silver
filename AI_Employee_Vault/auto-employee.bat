@echo off
REM ============================================================================
REM AUTO EMPLOYEE - One-Command Automation
REM ============================================================================
REM 
REM This script runs the complete AI Employee workflow:
REM 1. Processes LinkedIn posts from Drop/ folder
REM 2. Processes emails from Inbox/ folder
REM 3. Posts approved content to LinkedIn
REM 4. Sends email replies
REM 5. Moves completed items to Done/
REM
REM USAGE:
REM   Double-click this file, or run from command line:
REM     auto-employee.bat
REM
REM QUICK START:
REM   1. Drop LinkedIn post files in: Drop/
REM   2. Drop email files in: Inbox/
REM   3. Run: auto-employee.bat
REM   4. Watch the magic happen!
REM
REM ============================================================================

cd /d "%~dp0"

echo ============================================================================
echo AUTO EMPLOYEE - Digital FTE Automation
echo ============================================================================
echo.
echo Starting AI Employee workflow...
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found!
    echo Please install Python 3.10+ and add it to PATH
    pause
    exit /b 1
)

REM Run the auto employee script
echo [1/3] Processing LinkedIn posts and emails...
python scripts\auto_employee.py --full

if errorlevel 1 (
    echo.
    echo ERROR: Auto employee script failed
    pause
    exit /b 1
)

echo.
echo ============================================================================
echo WORKFLOW COMPLETE!
echo ============================================================================
echo.
echo Check the following folders for results:
echo   - Done/           - Completed items
echo   - Logs/           - Execution logs
echo   - linkedin_post_success.png - LinkedIn posting screenshot
echo.
echo To monitor continuously, run: auto-employee.bat --watch
echo.
pause
