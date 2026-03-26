# Auto Employee - One-Command Automation Guide

## Overview

The Auto Employee script provides **one-command automation** for your AI Employee workflow:

- ✅ **LinkedIn Posting**: Automatically posts content from Drop/ folder to LinkedIn
- ✅ **Email Processing**: Checks Gmail and processes emails from Inbox/ folder
- ✅ **File Workflow**: Manages complete workflow from Drop → Done
- ✅ **Continuous Monitoring**: Watch mode for automatic processing

## Quick Start

### Method 1: Double-Click (Easiest)

1. **Drop your files**:
   - LinkedIn posts → `AI_Employee_Vault/Drop/`
   - Emails → `AI_Employee_Vault/Inbox/`

2. **Run automation**:
   - Double-click `auto-employee.bat`

3. **Watch it work**:
   - Files move through: Drop → Needs_Action → Pending_Approval → Approved → Done
   - LinkedIn posts get published automatically
   - Emails get processed and replied to

### Method 2: Command Line

```bash
cd AI_Employee_Vault

# Run complete workflow
python scripts\auto_employee.py --full

# Or use the batch file
auto-employee.bat
```

## Usage Options

### Full Workflow (Recommended)

Processes everything - LinkedIn posts AND emails:

```bash
python scripts\auto_employee.py --full
```

### LinkedIn Posts Only

```bash
python scripts\auto_employee.py --linkedin
```

### Emails Only

```bash
python scripts\auto_employee.py --email
```

### Continuous Monitoring

Automatically checks for new files every 60 seconds:

```bash
python scripts\auto_employee.py --watch

# Custom interval (30 seconds)
python scripts\auto_employee.py --watch -i 30

# Or use batch file
auto-employee-watch.bat 30
```

### Disable Auto-Approval

Require manual approval before posting:

```bash
python scripts\auto_employee.py --full --no-auto-approve
```

## File Workflow

### LinkedIn Posts

```
1. Drop/new_post.md          ← You create here
2. Needs_Action/new_post.md  ← Auto-moved
3. Pending_Approval/         ← Review (if no-auto-approve)
4. Approved/                 ← Ready to post
5. [Posted to LinkedIn]      ← Automatic
6. Done/new_post.md          ← Completed with status
```

### Emails

```
1. Inbox/email.md            ← You create here
2. Needs_Action/email.md     ← Auto-moved
3. Approved/                 ← Ready to process
4. [Email sent via Gmail]    ← Automatic
5. Done/email.md             ← Completed
```

## Example: Create a LinkedIn Post

### Step 1: Create Post File

Create `Drop/my_post.md`:

```markdown
---
type: linkedin_post
status: draft
---

Just completed Hackathon 0! 🎉

Built an AI Employee that automates my daily work using:
- Python watchers for monitoring
- Claude Code for reasoning
- Playwright for browser automation

The future of work is here!

#AI #Automation #Hackathon
```

### Step 2: Run Automation

```bash
auto-employee.bat
```

### Step 3: Watch Magic Happen

```
[1/3] Processing Drop folder (LinkedIn posts)...
Processing: my_post.md
  → Moved to Needs_Action/
  → Created improved version
  → Created improvement plan
  → Moved to Pending_Approval/
  → Auto-approved to Approved/

[2/3] Processing Inbox folder (Emails)...
Inbox folder not found

[3/3] Processing Approved folder (executing actions)...
Found 1 LinkedIn post(s) to publish
Posting: my_post.md
  ✓ Posted successfully
  → Moved to Done/

WORKFLOW COMPLETE!
LinkedIn posts processed: 1
```

## Troubleshooting

### LinkedIn Posting Fails

**Problem**: Browser crashes or posting fails

**Solution**:
1. Run setup first:
   ```bash
   python scripts\linkedin_poster.py --setup
   ```

2. Check credentials in `.env`:
   ```
   LINKEDIN_EMAIL=your@email.com
   LINKEDIN_PASSWORD=yourpassword
   ```

3. Restart browser session:
   ```bash
   python scripts\linkedin_poster.py --test
   ```

### Python Not Found

**Problem**: `python is not recognized`

**Solution**:
1. Install Python 3.10+ from python.org
2. Add Python to PATH during installation
3. Restart command prompt

### Missing Dependencies

**Problem**: Import errors

**Solution**:
```bash
cd AI_Employee_Vault
pip install -r requirements.txt
```

Or install manually:
```bash
pip install playwright python-dotenv
python -m playwright install chromium
```

## Continuous Monitoring Setup

### Run as Background Service

For 24/7 monitoring, use Windows Task Scheduler:

1. Open Task Scheduler
2. Create Basic Task
3. Trigger: "At startup"
4. Action: "Start a program"
5. Program: `auto-employee-watch.bat`
6. Start in: `D:\Hackathon_0\personal-ai-employee-FTE-Silver\AI_Employee_Vault\`

### Run in Background (Manual)

```bash
# Start in background
start /B auto-employee-watch.bat 60
```

## Logs and Debugging

### View Logs

All activity is logged to:
- `auto_employee.log` - Main automation log
- `linkedin_poster.log` - LinkedIn posting log
- `Logs/` folder - Detailed execution logs

### Debug Mode

Enable verbose logging:
```bash
set LOG_LEVEL=DEBUG
python scripts\auto_employee.py --full
```

### Check Status

```bash
# Check LinkedIn session
python scripts\linkedin_poster.py --test

# Check Gmail auth
python scripts\authenticate_gmail.py

# View dashboard
type Dashboard.md
```

## Advanced Configuration

### Custom Vault Path

```bash
python scripts\auto_employee.py --full --vault "C:\MyVault"
```

### Environment Variables

Add to `.env`:

```bash
# Logging
LOG_LEVEL=INFO

# LinkedIn
LINKEDIN_EMAIL=your@email.com
LINKEDIN_PASSWORD=yourpassword
LINKEDIN_SESSION_PATH=./linkedin_session

# Gmail
GMAIL_CREDENTIALS_FILE=credentials.json
GMAIL_TOKEN_FILE=token.json
```

## Integration with Qwen Code

For complex tasks requiring AI reasoning:

```bash
# Process with Qwen Code
python scripts\orchestrator.py

# Or use Ralph Loop for autonomous processing
python scripts\ralph_loop.py "Process all pending tasks"
```

## Best Practices

1. **One Post at a Time**: Process one LinkedIn post per run for best reliability
2. **Review First**: Use `--no-auto-approve` for sensitive content
3. **Monitor Logs**: Check logs regularly for issues
4. **Backup Vault**: Regular backups of your Obsidian vault
5. **Test Credentials**: Periodically test LinkedIn and Gmail auth

## Support

For issues:
1. Check logs in `Logs/` folder
2. Run `--test` commands to verify setup
3. Review `.env` configuration
4. Ensure browser is up to date

---

**Created for Personal AI Employee Hackathon 0**
**Digital FTE - Your 24/7 AI Employee**
