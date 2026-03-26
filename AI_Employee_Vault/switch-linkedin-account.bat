@echo off
REM ============================================================================
REM CLEAR LINKEDIN SESSION AND RE-AUTHENTICATE
REM ============================================================================
REM This script will:
REM 1. Delete the saved LinkedIn session
REM 2. Open browser for login with new account
REM 3. Save the new session for future automated posting
REM ============================================================================

cd /d "%~dp0"

echo ============================================================================
echo LINKEDIN ACCOUNT SWITCHER
echo ============================================================================
echo.
echo This will clear your LinkedIn session and let you login with a new account.
echo.
echo BEFORE WE START:
echo - Make sure you know your new LinkedIn email and password
echo - Update .env file with new credentials (optional)
echo.
echo   LINKEDIN_EMAIL=your-new-email@example.com
echo   LINKEDIN_PASSWORD=your-new-password
echo.
pause

echo.
echo Step 1: Clearing LinkedIn session...
python scripts\clear_linkedin_session.py --clear

if errorlevel 1 (
    echo.
    echo ERROR: Failed to clear session
    pause
    exit /b 1
)

echo.
echo ============================================================================
echo Step 2: Re-authenticating with new account
echo ============================================================================
echo.

python scripts\clear_linkedin_session.py --reauth

if errorlevel 1 (
    echo.
    echo ERROR: Re-authentication failed
    echo.
    echo You can try again by running:
    echo   python scripts\linkedin_poster.py --setup
    echo.
    pause
    exit /b 1
)

echo.
echo ============================================================================
echo ALL DONE!
echo ============================================================================
echo.
echo Your LinkedIn session has been updated with the new account.
echo.
echo To post to LinkedIn, run:
echo   mcp-post-linkedin.bat
echo   OR
echo   python scripts\linkedin_poster.py --post
echo.
pause
