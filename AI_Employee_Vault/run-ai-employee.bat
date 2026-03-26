@echo off
REM ============================================================================
REM RUN AI EMPLOYEE - Continuous Automation
REM ============================================================================
REM This will run your AI Employee continuously to:
REM 1. Monitor Gmail Inbox for new emails and auto-reply
REM 2. Monitor Drop/ folder for LinkedIn posts and emails
REM 3. Process files through: Needs_Action -> Pending_Approval -> Approved -> Done
REM 4. Post to LinkedIn automatically
REM 5. Send emails automatically
REM
REM USAGE: Just double-click this file and let it run!
REM Press Ctrl+C to stop
REM ============================================================================

cd /d "%~dp0"

echo ============================================================================
echo AI EMPLOYEE - Continuous Automation
echo ============================================================================
echo.
echo Your AI Employee is now running continuously!
echo.
echo What it will do:
echo   1. Check Gmail every 60 seconds for new emails
echo   2. Auto-reply to emails with polite, human-like responses
echo   3. Monitor Drop/ folder for new files
echo   4. Process LinkedIn posts through approval workflow
echo   5. Send emails to recipients automatically
echo.
echo Folder Structure:
echo   - Drop/           : Drop files here for processing
echo   - Inbox/          : New emails appear here
echo   - Needs_Action/   : Files awaiting AI analysis
echo   - Pending_Approval/ : Files awaiting your approval
echo   - Approved/       : Approved files ready for action
echo   - Done/           : Completed actions
echo.
echo Logs:
echo   - ai_employee.log : Main automation log
echo   - gmail_watcher.log : Email monitoring log
echo   - linkedin_watcher.log : LinkedIn monitoring log
echo.
echo Press Ctrl+C to stop the AI Employee
echo ============================================================================
echo.
echo Starting AI Employee...
echo.

:loop
python scripts\ai_employee_orchestrator.py

if errorlevel 1 (
    echo.
    echo ============================================================================
    echo ERROR: AI Employee encountered an error
    echo ============================================================================
    echo.
    echo Check ai_employee.log for details.
    echo Restarting in 10 seconds...
    echo.
    timeout /t 10 /nobreak >nul
    goto loop
)

echo.
echo AI Employee stopped. Restarting...
echo.
timeout /t 5 /nobreak >nul
goto loop
