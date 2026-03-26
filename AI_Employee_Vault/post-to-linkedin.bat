@echo off
REM ============================================================================
REM POST TO LINKEDIN - BEST VERSION
REM ============================================================================
REM This will:
REM 1. Open LinkedIn in your browser
REM 2. Navigate to the post creation dialog
REM 3. Type your content
REM 4. Click the BLUE "Post" button using ember ID selector
REM 5. Take screenshots for verification
REM
REM USAGE: Just double-click this file!
REM ============================================================================

cd /d "%~dp0"

echo ============================================================================
echo POST TO LINKEDIN
echo ============================================================================
echo.
echo This script will:
echo   1. Open LinkedIn in Chrome
echo   2. Navigate to post creation
echo   3. Type your content
echo   4. Click the Post button (using ember ID: ember87/ember91)
echo   5. Save screenshots
echo.
echo Check these files after running:
echo   - simple_content_entered.png  (shows your content typed)
echo   - simple_post_clicked.png     (shows after clicking Post)
echo   - simple_linkedin_post.log    (detailed log)
echo.
echo Press any key to start...
pause >nul

echo.
echo Starting LinkedIn post...
echo.

python scripts\simple_linkedin_post.py

if errorlevel 1 (
    echo.
    echo ============================================================================
    echo POSTING FAILED
    echo ============================================================================
    echo.
    echo Check simple_linkedin_post.log for details.
    echo.
    pause
    exit /b 1
)

echo.
echo ============================================================================
echo SUCCESS! Post should be on LinkedIn now!
echo ============================================================================
echo.
echo Check your LinkedIn profile to verify the post was published.
echo.
pause
