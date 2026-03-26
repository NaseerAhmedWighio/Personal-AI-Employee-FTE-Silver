@echo off
REM ============================================================================
REM GMAIL API SETUP
REM ============================================================================
REM This script will:
REM 1. Check if credentials.json exists
REM 2. Open browser for OAuth authentication
REM 3. Save token for future email sending
REM
REM BEFORE RUNNING:
REM You need credentials.json from Google Cloud Console
REM Place it in: scripts\credentials\credentials.json
REM
REM USAGE: Just double-click this file
REM ============================================================================

cd /d "%~dp0"

echo ============================================================================
echo GMAIL API SETUP
echo ============================================================================
echo.
echo BEFORE WE START:
echo You need to download credentials.json from Google Cloud Console.
echo.
echo Quick guide:
echo 1. Go to: https://console.cloud.google.com/
echo 2. Create new project (or select existing)
echo 3. Enable "Gmail API"
echo 4. Create OAuth 2.0 credentials (Desktop app)
echo 5. Download credentials.json
echo 6. Place in: scripts\credentials\credentials.json
echo.
echo ============================================================================
echo.

REM Check if credentials file exists
if not exist "scripts\credentials\credentials.json" (
    echo ERROR: credentials.json not found!
    echo.
    echo Please download it from Google Cloud Console and place it in:
    echo   scripts\credentials\credentials.json
    echo.
    echo After placing the file, run this script again.
    pause
    exit /b 1
)

echo Credentials file found!
echo.
echo Starting Gmail authentication...
echo.
echo A browser window will open.
echo Login with your Google account and grant permissions.
echo.
pause

python scripts\authenticate_gmail.py

if errorlevel 1 (
    echo.
    echo ERROR: Authentication failed!
    echo Please check the error message above.
    pause
    exit /b 1
)

echo.
echo ============================================================================
echo GMAIL SETUP COMPLETE!
echo ============================================================================
echo.
echo Your Gmail token has been saved.
echo Future emails will be sent using this authenticated account.
echo.
echo To send your pending email, run: auto-employee.bat
echo.
pause
