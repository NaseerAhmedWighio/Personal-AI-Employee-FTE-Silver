@echo off
REM ============================================================================
REM Windows Task Scheduler Setup for AI Employee
REM ============================================================================
REM This script creates scheduled tasks for:
REM 1. Start all watchers on system startup
REM 2. Run scheduler check every hour
REM 3. Generate daily CEO briefing at 8:00 AM
REM 4. Process Drop folder every 15 minutes
REM ============================================================================

cd /d "%~dp0"

echo ============================================================================
echo AI Employee - Windows Task Scheduler Setup
echo ============================================================================
echo.

REM Get absolute path to vault
set VAULT_PATH=%CD%
set PYTHON_CMD=python

echo Vault Path: %VAULT_PATH%
echo Python Command: %PYTHON_CMD%
echo.

echo This will create the following scheduled tasks:
echo   1. AI Employee - Startup (runs on system boot)
echo   2. AI Employee - Hourly Check (runs every hour)
echo   3. AI Employee - Daily Briefing (runs daily at 8 AM)
echo   4. AI Employee - Process Drop (runs every 15 minutes)
echo.
echo NOTE: These tasks will run with SYSTEM privileges.
echo.
pause

echo.
echo Creating scheduled tasks...
echo.

REM Task 1: Start all watchers on system startup
echo [1/4] Creating: AI Employee - Startup...
schtasks /create /tn "AI Employee - Startup" ^
  /tr "\"%PYTHON_CMD%\" \"%VAULT_PATH%\AI_Employee_Vault\scripts\start_all_watchers.py\"" ^
  /sc onstart /ru SYSTEM /rl highest /f
if errorlevel 1 (
    echo ERROR: Failed to create startup task
) else (
    echo SUCCESS: Startup task created
)
echo.

REM Task 2: Run scheduler check every hour
echo [2/4] Creating: AI Employee - Hourly Check...
schtasks /create /tn "AI Employee - Hourly Check" ^
  /tr "\"%PYTHON_CMD%\" \"%VAULT_PATH%\AI_Employee_Vault\scripts\scheduler.py\"" ^
  /sc hourly /ru SYSTEM /rl highest /f
if errorlevel 1 (
    echo ERROR: Failed to create hourly task
) else (
    echo SUCCESS: Hourly task created
)
echo.

REM Task 3: Daily CEO Briefing at 8:00 AM
echo [3/4] Creating: AI Employee - Daily Briefing...
schtasks /create /tn "AI Employee - Daily Briefing" ^
  /tr "\"%PYTHON_CMD%\" \"%VAULT_PATH%\AI_Employee_Vault\scripts\ceo_briefing.py\"" ^
  /sc daily /st 08:00 /ru SYSTEM /rl highest /f
if errorlevel 1 (
    echo ERROR: Failed to create daily briefing task
) else (
    echo SUCCESS: Daily briefing task created
)
echo.

REM Task 4: Process Drop folder every 15 minutes
echo [4/4] Creating: AI Employee - Process Drop...
schtasks /create /tn "AI Employee - Process Drop" ^
  /tr "\"%PYTHON_CMD%\" \"%VAULT_PATH%\AI_Employee_Vault\scripts\auto_employee.py --full\"" ^
  /sc minute /mo 15 /ru SYSTEM /rl highest /f
if errorlevel 1 (
    echo ERROR: Failed to create process drop task
) else (
    echo SUCCESS: Process drop task created
)
echo.

echo ============================================================================
echo SETUP COMPLETE!
echo ============================================================================
echo.
echo Created tasks:
echo   1. AI Employee - Startup
echo   2. AI Employee - Hourly Check
echo   3. AI Employee - Daily Briefing
echo   4. AI Employee - Process Drop
echo.
echo To view tasks:
echo   1. Press Win + R
echo   2. Type: taskschd.msc
echo   3. Look in "Task Scheduler Library"
echo.
echo To run tasks manually:
echo   schtasks /run /tn "AI Employee - Startup"
echo   schtasks /run /tn "AI Employee - Hourly Check"
echo   schtasks /run /tn "AI Employee - Daily Briefing"
echo   schtasks /run /tn "AI Employee - Process Drop"
echo.
echo To delete tasks:
echo   schtasks /delete /tn "AI Employee - Startup" /f
echo   schtasks /delete /tn "AI Employee - Hourly Check" /f
echo   schtasks /delete /tn "AI Employee - Daily Briefing" /f
echo   schtasks /delete /tn "AI Employee - Process Drop" /f
echo.
echo To test all tasks:
echo   schtasks /run /tn "AI Employee - Process Drop"
echo.
echo ============================================================================
echo.
echo Silver Tier Requirement 7: COMPLETE!
echo.
pause
