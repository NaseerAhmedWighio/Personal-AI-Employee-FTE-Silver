@echo off
REM ============================================================================
REM CLEAR LINKEDIN SESSION
REM ============================================================================
REM This script will:
REM 1. Stop any running LinkedIn processes
REM 2. Delete the LinkedIn session folder
REM 3. Allow you to login with a different account
REM ============================================================================

cd /d "%~dp0"

echo ============================================================================
echo CLEAR LINKEDIN SESSION
echo ============================================================================
echo.
echo This will delete your saved LinkedIn session.
echo You will need to login again with your credentials.
echo.
pause

echo.
echo Deleting LinkedIn session folder...

if exist "linkedin_session" (
    rmdir /s /q linkedin_session
    echo ✓ LinkedIn session deleted!
) else (
    echo ℹ No LinkedIn session found (already clean)
)

echo.
echo ============================================================================
echo SESSION CLEARED!
echo ============================================================================
echo.
echo To login with a new account, run:
echo   python scripts\linkedin_poster.py --setup
echo.
echo Or update credentials in .env file:
echo   LINKEDIN_EMAIL=your-new-email@example.com
echo   LINKEDIN_PASSWORD=your-new-password
echo.
pause
