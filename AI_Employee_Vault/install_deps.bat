@echo off
echo ========================================
echo  AI Employee - Dependency Installer
echo ========================================
echo.

echo Step 1: Installing core dependencies...
pip install watchdog google-auth-oauthlib google-auth-httplib2 google-api-python-client python-dotenv requests --only-binary :all:
if errorlevel 1 (
    echo ERROR: Failed to install core dependencies
    pause
    exit /b 1
)
echo.

echo Step 2: Installing Playwright (pre-built binary)...
pip install playwright --only-binary :all:
if errorlevel 1 (
    echo ERROR: Failed to install Playwright
    echo Trying alternative method...
    pip install playwright
)
echo.

echo Step 3: Installing Playwright browsers...
python -m playwright install chromium
if errorlevel 1 (
    echo ERROR: Failed to install Chromium browser
    pause
    exit /b 1
)
echo.

echo ========================================
echo  Installation Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Authenticate LinkedIn: python scripts/linkedin_auth_browser.py
echo 2. Authenticate WhatsApp: python scripts/whatsapp_watcher.py --setup
echo 3. Authenticate Gmail: python scripts/generate-gmail-auth-url.py
echo.
pause
