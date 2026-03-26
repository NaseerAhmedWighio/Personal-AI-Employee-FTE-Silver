@echo off
echo ========================================
echo  Manual Playwright Browser Installer
echo ========================================
echo.
echo This script will download and install Chromium manually.
echo.
echo STEP 1: Download Chrome for Testing
echo ========================================
echo.
echo Please download Chrome for Testing from:
echo https://googlechromelabs.github.io/chrome-for-testing/
echo.
echo Or use this direct link:
echo https://edgedl.me.gvt1.com/edgedl/chrome/chrome-for-testing/145.0.7632.6/win64/chrome-win64.zip
echo.
echo Download the file (about 173 MB) and save it to:
echo %TEMP%\chrome-win64.zip
echo.
pause

echo.
echo STEP 2: Extract and Install
echo ========================================
echo.

REM Create Playwright browser directory
set PLAYWRIGHT_DIR=%USERPROFILE%\AppData\Local\ms-playwright\chromium-1208
if not exist "%PLAYWRIGHT_DIR%" (
    mkdir "%PLAYWRIGHT_DIR%"
    echo Created directory: %PLAYWRIGHT_DIR%
)

REM Check if downloaded file exists
if exist "%TEMP%\chrome-win64.zip" (
    echo Extracting chrome-win64.zip to %PLAYWRIGHT_DIR%...
    powershell -Command "Expand-Archive -Path '%TEMP%\chrome-win64.zip' -DestinationPath '%PLAYWRIGHT_DIR%' -Force"
    echo.
    echo Installation complete!
    echo.
    echo Testing Playwright...
    cd /d "%~dp0"
    python -c "from playwright.sync_api import sync_playwright; p = sync_playwright().start(); b = p.chromium.launch(headless=True); print('SUCCESS: Browser version:', b.version); b.close(); p.stop()"
) else (
    echo Downloaded file not found at %TEMP%\chrome-win64.zip
    echo.
    echo Please download the file and run this script again.
)

echo.
pause
