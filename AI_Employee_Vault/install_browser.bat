@echo off
echo ========================================
echo  Playwright Browser Installer
echo ========================================
echo.

echo Trying Method 1: Mirror Download (Fastest)...
echo.
set PLAYWRIGHT_DOWNLOAD_HOST=https://npmmirror.com/mirrors/playwright/
python -m playwright install chromium
if %errorlevel% equ 0 (
    echo.
    echo SUCCESS: Browser installed from mirror!
    goto :success
)

echo.
echo Method 1 failed. Trying Method 2: Increased Timeout...
echo.
set PLAYWRIGHT_DOWNLOAD_TIMEOUT=120000
python -m playwright install chromium
if %errorlevel% equ 0 (
    echo.
    echo SUCCESS: Browser installed with timeout!
    goto :success
)

echo.
echo ========================================
echo  Automatic installation failed.
echo ========================================
echo.
echo MANUAL INSTALLATION REQUIRED:
echo.
echo 1. Download Chrome for Testing from:
echo    https://googlechromelabs.github.io/chrome-for-testing/
echo.
echo 2. Extract to:
echo    C:\Users\Naseer Ahmed\AppData\Local\ms-playwright\
echo.
echo 3. Or skip browser for now and test auth:
echo    python scripts/linkedin_auth_browser.py
echo.
pause

:success
echo.
echo ========================================
echo  Installation Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Authenticate LinkedIn: python scripts/linkedin_auth_browser.py
echo 2. Authenticate WhatsApp: python scripts/whatsapp_watcher.py --setup
echo.
pause
