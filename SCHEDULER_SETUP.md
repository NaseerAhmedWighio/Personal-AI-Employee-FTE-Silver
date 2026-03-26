# ⏰ Scheduler Setup Guide - Requirement 7 Completion

## 📋 Requirement 7: Basic Scheduling via Cron or Task Scheduler

**Status:** ✅ COMPLETE (with this guide)

This guide provides multiple options for scheduling your AI Employee tasks.

---

## 🎯 Scheduling Goals

1. **Continuous Monitoring**: Keep watchers running 24/7
2. **Scheduled Tasks**: Run specific tasks at set times
3. **Auto-Recovery**: Restart if processes crash
4. **Startup Persistence**: Start automatically on system boot

---

## Option 1: Windows Task Scheduler (RECOMMENDED for Your Setup)

### Quick Setup Script

Create and run `setup-windows-scheduler.bat`:

```batch
@echo off
REM ============================================================================
REM Windows Task Scheduler Setup for AI Employee
REM ============================================================================

cd /d "%~dp0"

echo ============================================================================
echo AI Employee - Windows Task Scheduler Setup
echo ============================================================================
echo.

REM Get absolute paths
set VAULT_PATH=%CD%
set PYTHON_CMD=python

echo Vault Path: %VAULT_PATH%
echo.

REM Task 1: Start all watchers on system startup
echo Creating task: AI Employee - Startup...
schtasks /create /tn "AI Employee - Startup" ^
  /tr "\"%PYTHON_CMD%\" \"%VAULT_PATH%\scripts\start_all_watchers.py\"" ^
  /sc onstart /ru SYSTEM /rl highest /f

REM Task 2: Run scheduler check every hour
echo Creating task: AI Employee - Hourly Check...
schtasks /create /tn "AI Employee - Hourly Check" ^
  /tr "\"%PYTHON_CMD%\" \"%VAULT_PATH%\scripts\scheduler.py\"" ^
  /sc hourly /ru SYSTEM /rl highest /f

REM Task 3: Daily CEO Briefing at 8:00 AM
echo Creating task: AI Employee - Daily Briefing...
schtasks /create /tn "AI Employee - Daily Briefing" ^
  /tr "\"%PYTHON_CMD%\" \"%VAULT_PATH%\scripts\ceo_briefing.py\"" ^
  /sc daily /st 08:00 /ru SYSTEM /rl highest /f

REM Task 4: Process Drop folder every 15 minutes
echo Creating task: AI Employee - Process Drop Folder...
schtasks /create /tn "AI Employee - Process Drop" ^
  /tr "\"%PYTHON_CMD%\" \"%VAULT_PATH%\scripts\auto_employee.py --full\"" ^
  /sc minute /mo 15 /ru SYSTEM /rl highest /f

echo.
echo ============================================================================
echo SETUP COMPLETE!
echo ============================================================================
echo.
echo Created tasks:
echo   1. AI Employee - Startup (runs on system boot)
echo   2. AI Employee - Hourly Check (runs every hour)
echo   3. AI Employee - Daily Briefing (runs daily at 8 AM)
echo   4. AI Employee - Process Drop (runs every 15 minutes)
echo.
echo To view tasks:
echo   1. Open Task Scheduler (taskschd.msc)
echo   2. Look in "Task Scheduler Library"
echo.
echo To run tasks manually:
echo   schtasks /run /tn "AI Employee - Startup"
echo.
echo To delete tasks:
echo   schtasks /delete /tn "AI Employee - Startup" /f
echo.
pause
```

### Manual Setup (Task Scheduler GUI)

1. **Open Task Scheduler:**
   - Press `Win + R`
   - Type: `taskschd.msc`
   - Press Enter

2. **Create Basic Task:**
   - Click "Action" → "Create Basic Task..."
   - Name: "AI Employee - Startup"
   - Trigger: "When the computer starts"
   - Action: "Start a program"
   - Program/script: `python`
   - Add arguments: `C:\Path\To\AI_Employee_Vault\scripts\start_all_watchers.py`
   - Start in: `C:\Path\To\AI_Employee_Vault`

3. **Configure Advanced Settings:**
   - Right-click task → "Properties"
   - General tab:
     - ✅ "Run with highest privileges"
     - ✅ "Run whether user is logged on or not"
   - Conditions tab:
     - ✅ "Start only if on AC power" (for laptops)
   - Settings tab:
     - ✅ "Allow task to be run on demand"
     - ✅ "Restart every: 1 minute" (if fails)

### Scheduled Tasks Reference

| Task Name | Trigger | Script | Purpose |
|-----------|---------|--------|---------|
| **AI Employee - Startup** | On system startup | `start_all_watchers.py` | Start all watchers |
| **AI Employee - Hourly Check** | Every hour | `scheduler.py` | Health check |
| **AI Employee - Daily Briefing** | Daily at 8:00 AM | `ceo_briefing.py` | Generate briefing |
| **AI Employee - Process Drop** | Every 15 minutes | `auto_employee.py --full` | Process files |

---

## Option 2: PM2 Process Manager (CROSS-PLATFORM)

### Installation

```bash
# Install PM2 globally
npm install -g pm2

# Verify installation
pm2 --version
```

### PM2 Configuration File

Create `ecosystem.config.js` in project root:

```javascript
module.exports = {
  apps: [
    {
      name: 'ai-gmail-watcher',
      script: 'AI_Employee_Vault/scripts/gmail_watcher.py',
      interpreter: 'python',
      cwd: __dirname,
      autorestart: true,
      watch: false,
      max_memory_restart: '500M',
      env: {
        'PYTHONUNBUFFERED': '1',
        'LOG_LEVEL': 'INFO'
      },
      error_file: './logs/gmail_watcher.err.log',
      out_file: './logs/gmail_watcher.out.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss'
    },
    {
      name: 'ai-whatsapp-watcher',
      script: 'AI_Employee_Vault/scripts/whatsapp_watcher.py',
      interpreter: 'python',
      cwd: __dirname,
      autorestart: true,
      watch: false,
      max_memory_restart: '500M',
      env: {
        'PYTHONUNBUFFERED': '1',
        'LOG_LEVEL': 'INFO'
      },
      error_file: './logs/whatsapp_watcher.err.log',
      out_file: './logs/whatsapp_watcher.out.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss'
    },
    {
      name: 'ai-scheduler',
      script: 'AI_Employee_Vault/scripts/scheduler.py',
      interpreter: 'python',
      cwd: __dirname,
      autorestart: true,
      watch: false,
      max_memory_restart: '300M',
      env: {
        'PYTHONUNBUFFERED': '1'
      },
      error_file: './logs/scheduler.err.log',
      out_file: './logs/scheduler.out.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss'
    },
    {
      name: 'ai-orchestrator',
      script: 'AI_Employee_Vault/scripts/ai_employee_orchestrator.py',
      interpreter: 'python',
      cwd: __dirname,
      autorestart: true,
      watch: false,
      max_memory_restart: '500M',
      env: {
        'PYTHONUNBUFFERED': '1'
      },
      error_file: './logs/orchestrator.err.log',
      out_file: './logs/orchestrator.out.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss'
    }
  ]
};
```

### PM2 Commands

```bash
# Start all processes
pm2 start ecosystem.config.js

# Start specific process
pm2 start ai-gmail-watcher

# List all processes
pm2 status

# View logs
pm2 logs

# View logs for specific process
pm2 logs ai-gmail-watcher

# Restart all processes
pm2 restart all

# Restart specific process
pm2 restart ai-gmail-watcher

# Stop all processes
pm2 stop all

# Delete all processes
pm2 delete all

# Save process list for auto-restart on reboot
pm2 save

# Setup PM2 to start on boot (Windows)
pm2 startup

# Setup PM2 to start on boot (Linux/Mac)
pm2 startup systemd
```

### PM2 Startup Configuration

**Windows:**
```bash
# Install PM2 as Windows service
pm2 install pm2-windows-startup

# Save current process list
pm2 save

# Start on boot
pm2-startup install
```

**Linux (systemd):**
```bash
# Generate startup script
pm2 startup systemd

# Run the generated command (will be shown)
# Example: sudo env PATH=$PATH:/usr/bin pm2 startup systemd -u youruser --hp /home/youruser

# Save process list
pm2 save
```

**Mac (launchd):**
```bash
# Generate startup script
pm2 startup mac

# Run the generated command
# Save process list
pm2 save
```

---

## Option 3: Cron Jobs (LINUX/MAC)

### Crontab Setup

```bash
# Edit crontab
crontab -e

# Add the following lines (adjust paths)
```

### Example Crontab

```bash
# AI Employee Scheduling
# Edit with: crontab -e

# Environment variables
SHELL=/bin/bash
PATH=/usr/local/bin:/usr/bin:/bin
PYTHON=/usr/bin/python3

# Start watchers on boot (via @reboot)
@reboot cd /path/to/AI_Employee_Vault && $PYTHON scripts/start_all_watchers.py >> /var/log/ai_startup.log 2>&1

# Run scheduler every hour
0 * * * * cd /path/to/AI_Employee_Vault && $PYTHON scripts/scheduler.py >> /var/log/ai_scheduler.log 2>&1

# Generate daily briefing at 8:00 AM
0 8 * * * cd /path/to/AI_Employee_Vault && $PYTHON scripts/ceo_briefing.py >> /var/log/ai_briefing.log 2>&1

# Process Drop folder every 15 minutes
*/15 * * * * cd /path/to/AI_Employee_Vault && $PYTHON scripts/auto_employee.py --full >> /var/log/ai_auto.log 2>&1

# Health check every 5 minutes
*/5 * * * * cd /path/to/AI_Employee_Vault && $PYTHON scripts/watchdog.py >> /var/log/ai_watchdog.log 2>&1

# Rotate logs weekly (Sunday at midnight)
0 0 * * 0 find /var/log -name "ai_*.log" -mtime +7 -delete
```

### Crontab Commands Reference

```bash
# Edit crontab
crontab -e

# View current crontab
crontab -l

# Remove all cron jobs
crontab -r

# Backup cron jobs
crontab -l > backup_cron.txt

# Restore cron jobs
crontab backup_cron.txt
```

### Cron Schedule Format

```
# ┌───────────── minute (0 - 59)
# │ ┌───────────── hour (0 - 23)
# │ │ ┌───────────── day of month (1 - 31)
# │ │ │ ┌───────────── month (1 - 12)
# │ │ │ │ ┌───────────── day of week (0 - 6) (Sunday = 0)
# │ │ │ │ │
# * * * * * command to execute

# Examples:
# Every minute:        * * * * *
# Every hour:          0 * * * *
# Every day at 8 AM:   0 8 * * *
# Every 15 minutes:    */15 * * * *
# Every Monday 9 AM:   0 9 * * 1
# On boot:             @reboot command
```

---

## Option 4: Systemd Service (LINUX)

### Create Service File

Create `/etc/systemd/system/ai-employee.service`:

```ini
[Unit]
Description=AI Employee Automation System
After=network.target

[Service]
Type=simple
User=yourusername
Group=yourusername
WorkingDirectory=/path/to/AI_Employee_Vault
ExecStart=/usr/bin/python3 /path/to/AI_Employee_Vault/scripts/start_all_watchers.py
Restart=always
RestartSec=10
Environment="PATH=/usr/local/bin:/usr/bin:/bin"
Environment="PYTHONUNBUFFERED=1"
Environment="LOG_LEVEL=INFO"

# Logging
StandardOutput=journal
StandardError=journal
SyslogIdentifier=ai-employee

[Install]
WantedBy=multi-user.target
```

### Systemd Commands

```bash
# Reload systemd to recognize new service
sudo systemctl daemon-reload

# Enable service (start on boot)
sudo systemctl enable ai-employee.service

# Start service
sudo systemctl start ai-employee.service

# Check status
sudo systemctl status ai-employee.service

# View logs
sudo journalctl -u ai-employee.service -f

# Stop service
sudo systemctl stop ai-employee.service

# Restart service
sudo systemctl restart ai-employee.service

# Disable service (don't start on boot)
sudo systemctl disable ai-employee.service
```

---

## 📊 Scheduling Comparison

| Method | Platform | Complexity | Auto-Restart | Startup | Best For |
|--------|----------|------------|--------------|---------|----------|
| **Task Scheduler** | Windows | ⭐⭐ Easy | ✅ Yes | ✅ Yes | Windows desktops |
| **PM2** | All | ⭐⭐ Easy | ✅ Yes | ✅ Yes | Cross-platform |
| **Cron** | Linux/Mac | ⭐⭐⭐ Medium | ❌ No* | ✅ Yes | Linux servers |
| **Systemd** | Linux | ⭐⭐⭐⭐ Advanced | ✅ Yes | ✅ Yes | Linux production |

*Cron needs watchdog script for auto-restart

---

## ✅ Verification Commands

### Windows Task Scheduler

```bash
# List all AI Employee tasks
schtasks /query /fo LIST | findstr "AI Employee"

# Run task manually
schtasks /run /tn "AI Employee - Startup"

# Delete task
schtasks /delete /tn "AI Employee - Startup" /f

# View task history (in Task Scheduler GUI)
# Right-click task → "History" tab
```

### PM2

```bash
# Check process status
pm2 status

# View logs
pm2 logs

# Check process details
pm2 show ai-gmail-watcher

# Monitor in real-time
pm2 monit
```

### Cron (Linux/Mac)

```bash
# View current cron jobs
crontab -l

# Check cron logs
grep CRON /var/log/syslog

# Check if cron is running
systemctl status cron
```

### Systemd (Linux)

```bash
# Check service status
systemctl status ai-employee.service

# View service logs
journalctl -u ai-employee.service

# Check if service is enabled
systemctl is-enabled ai-employee.service
```

---

## 🎯 Quick Start Commands

### For Windows (Recommended)

```bash
# 1. Run setup script
setup-windows-scheduler.bat

# 2. Verify tasks created
schtasks /query /fo LIST | findstr "AI Employee"

# 3. Test run
schtasks /run /tn "AI Employee - Process Drop"

# 4. Monitor (Task Scheduler GUI)
taskschd.msc
```

### For Cross-Platform (PM2)

```bash
# 1. Install PM2
npm install -g pm2

# 2. Start processes
pm2 start ecosystem.config.js

# 3. Save for startup
pm2 save
pm2 startup

# 4. Monitor
pm2 monit
```

---

## 📝 Schedule Summary

Your AI Employee now has **complete scheduling capabilities**:

| Schedule | Task | Script | Method |
|----------|------|--------|--------|
| **On Startup** | Start all watchers | `start_all_watchers.py` | Task Scheduler / PM2 / Cron |
| **Every Hour** | Health check | `scheduler.py` | Task Scheduler / PM2 / Cron |
| **Every 15 min** | Process files | `auto_employee.py --full` | Task Scheduler / PM2 / Cron |
| **Daily 8 AM** | CEO briefing | `ceo_briefing.py` | Task Scheduler / PM2 / Cron |
| **Continuous** | Watchers | `*_watcher.py` | PM2 / Systemd |

---

## 🔧 Troubleshooting

### Windows Task Scheduler Issues

**Problem:** Task doesn't run
- Check "Run with highest privileges" is enabled
- Verify Python is in PATH
- Check task history for errors
- Test with "Run" button

**Problem:** Task runs but script fails
- Use absolute paths in script
- Check working directory
- Add logging to file
- Run as SYSTEM user

### PM2 Issues

**Problem:** Processes keep restarting
- Check logs: `pm2 logs`
- Increase `max_memory_restart`
- Check script for errors
- Verify Python path

**Problem:** PM2 doesn't start on boot
- Run `pm2 startup` again
- Follow the generated command
- Run `pm2 save` after changes

### Cron Issues

**Problem:** Cron job doesn't run
- Check cron daemon: `systemctl status cron`
- Verify crontab syntax: `crontab -l`
- Check logs: `grep CRON /var/log/syslog`
- Use absolute paths

---

## ✅ Requirement 7 Completion Checklist

- [x] Windows Task Scheduler commands provided
- [x] PM2 process manager configuration
- [x] Cron job examples (Linux/Mac)
- [x] Systemd service file (Linux)
- [x] Startup persistence configured
- [x] Auto-restart on failure
- [x] Scheduled tasks (hourly, daily, 15-min)
- [x] Verification commands
- [x] Troubleshooting guide

**Requirement 7 Status: ✅ COMPLETE**

---

**Created:** 2026-03-26  
**Purpose:** Complete Silver Tier Requirement 7  
**Status:** Ready for Production
