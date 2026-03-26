# 🤖 Personal AI Employee - Silver Tier (Digital FTE)

## 🎯 Project Overview

This is a **Silver Tier** implementation of the **Personal AI Employee** (Digital FTE) - an autonomous AI agent that manages personal and business affairs 24//7 using:

- **Qwen Code** as the reasoning/execution engine
- **Obsidian** (Markdown) as the knowledge base and dashboard GUI
- **Python Watcher scripts** for monitoring inputs (Gmail, WhatsApp, FileSystem, LinkedIn)
- **MCP Servers** for external actions (browser automation, email, Odoo accounting)

### Core Architecture: Perception → Reasoning → Action

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   WATCHERS      │────▶│   QWEN CODE      │────▶│   MCP SERVERS   │
│   (Senses)      │     │   (Brain)        │     │   (Hands)       │
│ - Gmail         │     │  - Reads tasks   │     │ - Browser       │
│ - WhatsApp      │     │  - Creates plans │     │ - Email         │
│ - FileSystem    │     │  - Ralph Loop    │     │ - Odoo          │
│ - LinkedIn      │     │                  │     │                 │
└─────────────────┘     └──────────────────┘     └──────────────────┘
                                │
                                ▼
                        ┌──────────────────┐
                        │   OBSIDIAN       │
                        │   (Memory/GUI)   │
                        │ - Dashboard.md   │
                        │ - Needs_Action/  │
                        │ - Done/          │
                        └──────────────────┘
```

---

## 📁 Complete Project Structure

```
personal-ai-employee-FTE-Silver/
│
├── README.md                              # This file
├── mcp-config.json                        # MCP servers configuration
├── skills-lock.json                       # Installed skills registry
├── Personal AI Employee Hackathon 0_....md  # Main documentation
│
├── .qwen/skills/                          # 7 Qwen Agent Skills
│   ├── browsing-with-playwright/          # Browser automation via MCP
│   ├── generate-briefing/                 # CEO briefing generation
│   ├── manage-approvals/                  # HITL approval workflow
│   ├── post-to-linkedin/                  # LinkedIn posting
│   ├── process-inbox/                     # Task processing
│   ├── send-email/                        # Gmail email sending
│   └── send-whatsapp/                     # WhatsApp messaging
│
├── AI_Employee_Vault/                     # Main Obsidian Vault
│   ├── Dashboard.md                       # Real-time summary
│   ├── Company_Handbook.md                # Rules of engagement
│   ├── Business_Goals.md                  # Q1/Q2 objectives
│   ├── .env                               # Environment variables
│   │
│   ├── scripts/                           # Python Automation Scripts
│   │   ├── base_watcher.py                # Base class for all watchers
│   │   ├── auto_employee.py               # Unified automation (LinkedIn + Email)
│   │   ├── ai_employee_orchestrator.py    # Continuous orchestration
│   │   ├── gmail_watcher.py               # Gmail monitoring with auto-reply
│   │   ├── whatsapp_watcher.py            # WhatsApp Web monitoring
│   │   ├── linkedin_poster.py             # LinkedIn posting (full version)
│   │   ├── simple_linkedin_post.py        # LinkedIn posting (simplified)
│   │   ├── mcp_linkedin_post.py           # LinkedIn posting via MCP skill
│   │   ├── filesystem_watcher.py          # File drop monitoring
│   │   ├── send_email.py                  # Gmail email sender
│   │   ├── authenticate_gmail.py          # Gmail OAuth authentication
│   │   ├── orchestrator.py                # Task orchestrator
│   │   ├── ralph_loop.py                  # Autonomous task completion loop
│   │   ├── scheduler.py                   # Periodic task scheduling
│   │   ├── ceo_briefing.py                # Weekly briefing generator
│   │   └── start_all_watchers.py          # Start all watchers at once
│   │
│   ├── mcp_servers/                       # Python MCP Servers
│   │   ├── browser_mcp_server.py          # Browser automation MCP
│   │   └── email_mcp_server.py            # Email handling MCP
│   │
│   ├── .bat/                              # Windows Batch Files (Quick Launch)
│   │   ├── install_deps.bat               # Install Python dependencies
│   │   ├── install_browser.bat            # Install Playwright browsers
│   │   ├── setup-gmail.bat                # Gmail OAuth setup wizard
│   │   ├── auto-employee.bat              # Run complete workflow once
│   │   ├── auto-employee-watch.bat        # Continuous monitoring mode
│   │   ├── run-ai-employee.bat            # Continuous AI employee loop
│   │   ├── post-to-linkedin.bat           # Post to LinkedIn (full automation)
│   │   └── mcp-post-linkedin.bat          # Post via MCP skill (recommended)
│   │
│   ├── Vault Folders (Workflow Stages)
│   │   ├── Drop/                          # 📥 Drop zone for new files
│   │   ├── Inbox/                         # 📧 New emails appear here
│   │   ├── Needs_Action/                  # 🔍 Files awaiting AI analysis
│   │   ├── Plans/                         # 📋 AI-generated action plans
│   │   ├── Pending_Approval/              # ⏳ Awaiting human review
│   │   ├── Approved/                      # ✅ Ready for execution
│   │   ├── Rejected/                      # ❌ Rejected items
│   │   ├── Done/                          # ✔️ Completed tasks archive
│   │   ├── Briefings/                     # CEO weekly briefings
│   │   └── Logs/                          # Audit logs (JSONL)
│   │
│   ├── Browser Sessions (Persistent)
│   │   ├── linkedin_session/              # LinkedIn browser session
│   │   └── whatsapp_session/              # WhatsApp browser session
│   │
│   └── Credentials
│       └── credentials/
│           ├── credentials.json           # Gmail OAuth credentials
│           └── token.pickle               # Gmail auth token
│
├── mcp_servers/                           # JavaScript MCP Servers
│   ├── email_mcp.js                       # Email MCP server (Node.js)
│   └── odoo_mcp.js                        # Odoo accounting server (Node.js)
│
└── odoo-setup/                            # Odoo ERP Configuration
    ├── docker-compose.yml                 # Docker setup
    └── config/odoo.conf                   # Odoo configuration
```

---

## 🚀 Quick Start Guide

### Step 1: Install Dependencies

```bash
cd AI_Employee_Vault

# Install all Python dependencies
install_deps.bat

# Or manually:
pip install watchdog google-auth-oauthlib google-auth-httplib2 google-api-python-client python-dotenv requests playwright
python -m playwright install chromium
```

### Step 2: Configure Environment

Edit `AI_Employee_Vault/.env`:

```bash
# Gmail OAuth
GMAIL_CREDENTIALS_PATH=./credentials/credentials.json

# LinkedIn Credentials
LINKEDIN_EMAIL=your-email@gmail.com
LINKEDIN_PASSWORD=your-password
LINKEDIN_SESSION_PATH=./linkedin_session

# WhatsApp Session
WHATSAPP_SESSION_PATH=./whatsapp_session

# Vault Configuration
VAULT_PATH=./AI_Employee_Vault
LOG_LEVEL=INFO
```

### Step 3: Authenticate Services

#### Gmail Authentication
```bash
# Run the setup wizard
setup-gmail.bat

# Or manually:
python scripts\authenticate_gmail.py
```

#### LinkedIn Authentication (First Time)
```bash
python scripts\linkedin_poster.py --setup
```

#### WhatsApp Authentication (First Time)
```bash
python scripts\whatsapp_watcher.py --vault ./AI_Employee_Vault --setup
```

### Step 4: Start Automation

#### Option A: One-Time Workflow
```bash
# Process all pending items once
auto-employee.bat
```

#### Option B: Continuous Monitoring
```bash
# Monitor continuously (checks every 60 seconds)
auto-employee-watch.bat

# Or custom interval (30 seconds)
auto-employee-watch.bat 30
```

#### Option C: Full AI Employee Loop
```bash
# Complete AI employee with continuous cycles
run-ai-employee.bat
```

---

## 📊 Complete Workflow

### File Processing Pipeline

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐     ┌─────────────┐
│   Drop/     │────▶│ Needs_Action/ │────▶│ Plans/      │────▶│ Pending_    │
│ (New Files) │     │ (AI Analysis) │     │ (AI Plans)  │     │ Approval/   │
└─────────────┘     └──────────────┘     └─────────────┘     └─────────────┘
                                                                   │
                                                                   ▼
┌─────────────┐     ┌──────────────┐     ┌─────────────┐     ┌─────────────┐
│    Done/    │◀────│  [Action      │◀────│  Approved/  │◀────│  Human      │
│ (Completed) │     │   Executed]   │     │ (Ready)     │     │  Review     │
└─────────────┘     └──────────────┘     └─────────────┘     └─────────────┘
```

### LinkedIn Post Workflow

1. **Create Post File** in `Drop/my_post.md`:
```markdown
---
type: linkedin_post
status: draft
---

Just completed Hackathon 0! 🎉

Built an AI Employee that automates:
- Gmail monitoring with auto-replies
- LinkedIn posting via browser automation
- WhatsApp urgent message monitoring

The future of work is here!

#AI #Automation #Hackathon
```

2. **Run Automation**:
```bash
auto-employee.bat
```

3. **Watch the Magic**:
```
[1/3] Processing Drop folder...
  → Moved to Needs_Action/
  → Created improved version
  → Created improvement plan
  → Moved to Pending_Approval/
  → Auto-approved to Approved/

[2/3] Processing Approved folder...
  → Posting to LinkedIn...
  ✓ Posted successfully!
  → Moved to Done/

WORKFLOW COMPLETE!
```

---

## 🛠️ Batch Files Reference

| Batch File | Purpose | Usage | Mode |
|------------|---------|-------|------|
| **`install_deps.bat`** | Install Python dependencies | Double-click | One-time |
| **`install_browser.bat`** | Install Playwright browsers | Double-click | One-time |
| **`setup-gmail.bat`** | Gmail OAuth setup wizard | Double-click | One-time |
| **`clear-linkedin-session.bat`** | Clear LinkedIn session | Double-click | One-time |
| **`switch-linkedin-account.bat`** | Clear & login with new account | Double-click | One-time |
| **`auto-employee.bat`** | Run complete workflow once | Double-click | Single-run |
| **`auto-employee-watch.bat`** | Continuous monitoring | Double-click | Continuous |
| **`run-ai-employee.bat`** | Full AI employee loop | Double-click | Continuous |
| **`post-to-linkedin.bat`** | Post to LinkedIn (full) | Double-click | Single-run |
| **`mcp-post-linkedin.bat`** | Post via MCP skill | Double-click | Single-run |

---

## 🐍 Python Scripts Reference

### Core Automation Scripts

| Script | Purpose | Command |
|--------|---------|---------|
| **`auto_employee.py`** | Unified automation (LinkedIn + Email) | `python scripts\auto_employee.py --full` |
| **`ai_employee_orchestrator.py`** | Continuous orchestration cycle | `python scripts\ai_employee_orchestrator.py` |
| **`orchestrator.py`** | Task orchestration | `python scripts\orchestrator.py` |
| **`ralph_loop.py`** | Autonomous task completion | `python scripts\ralph_loop.py "Task description"` |
| **`scheduler.py`** | Periodic task scheduling | `python scripts\scheduler.py` |

### Watcher Scripts (Input Monitoring)

| Script | Purpose | Command |
|--------|---------|---------|
| **`gmail_watcher.py`** | Monitor Gmail with auto-reply | `python scripts\gmail_watcher.py --continuous` |
| **`whatsapp_watcher.py`** | Monitor WhatsApp Web | `python scripts\whatsapp_watcher.py --vault ./AI_Employee_Vault` |
| **`filesystem_watcher.py`** | Monitor file drop folder | `python scripts\filesystem_watcher.py --vault ./AI_Employee_Vault --watch ~/Downloads` |
| **`linkedin_poster.py`** | LinkedIn posting automation | `python scripts\linkedin_poster.py --post` |
| **`start_all_watchers.py`** | Start all watchers at once | `python scripts\start_all_watchers.py` |

### Action Scripts (Output Execution)

| Script | Purpose | Command |
|--------|---------|---------|
| **`send_email.py`** | Send emails via Gmail API | `python scripts\send_email.py --to email@example.com --subject Hi --body Hello` |
| **`simple_linkedin_post.py`** | Simple LinkedIn poster | `python scripts\simple_linkedin_post.py` |
| **`mcp_linkedin_post.py`** | MCP-based LinkedIn poster | `python scripts\mcp_linkedin_post.py` |
| **`authenticate_gmail.py`** | Gmail OAuth authentication | `python scripts\authenticate_gmail.py` |
| **`ceo_briefing.py`** | Generate CEO briefings | `python scripts\ceo_briefing.py` |

### Utility Scripts

| Script | Purpose | Command |
|--------|---------|---------|
| **`base_watcher.py`** | Base class for all watchers | Import only |
| **`linkedin_auth_browser.py`** | LinkedIn browser auth | `python scripts\linkedin_auth_browser.py` |
| **`debug-linkedin-buttons.py`** | Debug LinkedIn button detection | `python scripts\debug-linkedin-buttons.py` |
| **`clear_linkedin_session.py`** | Clear session & switch account | `python scripts\clear_linkedin_session.py --reauth` |

---

## 🌐 MCP Servers Reference

### JavaScript MCP Servers

| Server | Port | Purpose | Command |
|--------|------|---------|---------|
| **`email_mcp.js`** | 3001 | Gmail email operations | `node mcp_servers\email_mcp.js` |
| **`odoo_mcp.js`** | 3002 | Odoo accounting operations | `node mcp_servers\odoo_mcp.js` |

### Python MCP Servers

| Server | Port | Purpose | Command |
|--------|------|---------|---------|
| **`browser_mcp_server.py`** | 8808 | Browser automation | `python AI_Employee_Vault\mcp_servers\browser_mcp_server.py` |
| **`email_mcp_server.py`** | 3003 | Email operations | `python AI_Employee_Vault\mcp_servers\email_mcp_server.py` |

### MCP Tools Available

#### Email MCP (`email_mcp.js`)
- `send_email` - Send email with approval workflow
- `list_unread` - List unread emails
- `search_emails` - Search emails by query
- `read_email` - Read full email content
- `mark_read` - Mark email as read
- `create_draft` - Create draft email

#### Odoo MCP (`odoo_mcp.js`)
- `create_invoice` - Create invoice in Odoo
- `log_payment` - Log payment for invoice
- `create_expense` - Log expense
- `get_accounting_summary` - Get accounting summary
- `get_customer_list` - Get customer list
- `health_check` - Check Odoo server health

#### Browser MCP (Playwright)
- `browser_navigate` - Navigate to URL
- `browser_snapshot` - Get accessibility snapshot
- `browser_click` - Click element
- `browser_type` - Type text into field
- `browser_fill_form` - Fill multiple fields
- `browser_take_screenshot` - Capture screenshot
- `browser_evaluate` - Execute JavaScript
- `browser_run_code` - Run Playwright code
- `browser_wait_for` - Wait for text/time
- `browser_close` - Close browser

---

## 🔐 Authentication Setup

### Gmail OAuth Setup

1. **Go to Google Cloud Console**:
   - Visit: https://console.cloud.google.com/
   - Create new project (or select existing)

2. **Enable Gmail API**:
   - Go to "APIs & Services" → "Library"
   - Search for "Gmail API" and enable

3. **Create OAuth Credentials**:
   - Go to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "OAuth 2.0 Client ID"
   - Application type: "Desktop app"
   - Download `credentials.json`

4. **Place Credentials**:
   ```
   AI_Employee_Vault/scripts/credentials/credentials.json
   ```

5. **Run Authentication**:
   ```bash
   setup-gmail.bat
   ```

6. **Complete OAuth Flow**:
   - Browser opens automatically
   - Login with Google account
   - Grant permissions
   - Token saved to `token.pickle`

### LinkedIn Authentication

```bash
# First time setup (QR code or login)
python scripts\linkedin_poster.py --setup

# Test connection
python scripts\linkedin_poster.py --test
```

### WhatsApp Authentication

```bash
# First time setup (QR code scan)
python scripts\whatsapp_watcher.py --vault ./AI_Employee_Vault --setup

# Test connection
python scripts\whatsapp_watcher.py --vault ./AI_Employee_Vault --test
```

### Switch LinkedIn Account

To change the LinkedIn account used for posting:

**Option 1: Quick Switch (Recommended)**
```bash
# Clear session and login with new account
switch-linkedin-account.bat
```

**Option 2: Manual Clear**
```bash
# Just clear the session
clear-linkedin-session.bat

# Then setup with new credentials
python scripts\linkedin_poster.py --setup
```

**Option 3: Command Line**
```bash
# Clear and re-authenticate in one command
python scripts\clear_linkedin_session.py --reauth

# Or clear only
python scripts\clear_linkedin_session.py --clear
```

**What Gets Cleared:**
- `AI_Employee_Vault/linkedin_session/` folder (browser cookies & cache)
- `AI_Employee_Vault/.linkedin_temp/` folder (temporary data)

**After Clearing:**
1. Browser opens automatically
2. Login with your new LinkedIn account
3. Session is saved for future automated posting
4. Update `.env` with new credentials (optional)

---

## 📝 Usage Examples

### 📥 Drop Folder File Formats

The **Drop/** folder is where you create files for automatic processing. Each file must include a `type:` field in the frontmatter to tell the AI Employee what action to take.

---

### Example 1: LinkedIn Post (Auto-Post)

**Create file:** `Drop/my_post.md`

```markdown
---
type: linkedin_post
status: draft
priority: normal
---

🎉 Exciting News!

I just completed building an AI Employee that automates:
✅ Gmail monitoring with auto-replies
✅ LinkedIn posting via browser automation
✅ WhatsApp urgent message monitoring

The future of work is here! 🚀

#AI #Automation #Hackathon #Innovation
```

**What happens:**
1. File detected in Drop/
2. AI analyzes and improves content
3. Moves through approval workflow
4. Posts to LinkedIn automatically
5. File moved to Done/

**Run:**
```bash
auto-employee.bat
```

---

### Example 2: Email (Auto-Send)

**Create file:** `Drop/send_email.md`

```markdown
---
type: email
send_email: client@example.com
subject: Project Update
cc: manager@company.com
priority: normal
---

Dear Client,

I hope this email finds you well.

I'm writing to provide you with an update on the project status:

✅ Phase 1: Complete
✅ Phase 2: In Progress
⏳ Phase 3: Scheduled for next week

Please let me know if you have any questions or concerns.

Best regards,
Your Name
Position
Company
```

**What happens:**
1. File detected in Drop/
2. AI validates recipient and content
3. Moves to Approved/ (if safe)
4. Sends via Gmail API
5. File moved to Done/ with sent timestamp

**Run:**
```bash
auto-employee.bat
```

**⚠️ Important:** Before sending emails, authenticate Gmail:
```bash
setup-gmail.bat
```

---

### Example 3: Email with Attachment

**Create file:** `Drop/email_with_attachment.md`

```markdown
---
type: email
send_email: partner@company.com
subject: Q1 Report Attached
attachments:
  - ./Documents/Q1_Report.pdf
  - ./Documents/Budget.xlsx
---

Dear Partner,

Please find attached the Q1 report and budget breakdown.

Key highlights:
- Revenue: $50,000
- Expenses: $30,000
- Net Profit: $20,000

Let's schedule a call to discuss.

Best regards,
Your Name
```

**Note:** Attachment paths are relative to vault root.

---

### Example 4: LinkedIn Post with Hashtags

**Create file:** `Drop/tech_post.md`

```markdown
---
type: linkedin_post
hashtags:
  - #AI
  - #Automation
  - #Technology
  - #Innovation
  - #MachineLearning
scheduled: false
---

🤖 The Future of Work is Here!

Just implemented an AI system that:

1️⃣ Monitors Gmail 24/7
2️⃣ Auto-replies to common queries
3️⃣ Posts to LinkedIn autonomously
4️⃣ Tracks urgent WhatsApp messages

This is not science fiction - this is today's reality!

What's your take on AI automation? 👇
```

---

### Example 5: Bulk Email (Multiple Recipients)

**Create file:** `Drop/newsletter.md`

```markdown
---
type: email
recipients:
  - client1@example.com
  - client2@example.com
  - client3@example.com
subject: Monthly Newsletter - March 2026
bcc:
  - archive@mycompany.com
---

Dear Valued Client,

Here's your monthly update:

📊 **This Month's Highlights:**
- Completed 5 major projects
- Launched new AI automation service
- Expanded team by 3 members

🎯 **Next Month's Goals:**
- Implement new CRM system
- Launch client portal
- Host webinar series

Thank you for your continued support!

Best regards,
The Team
```

---

### Example 6: LinkedIn Article (Long Form)

**Create file:** `Drop/article.md`

```markdown
---
type: linkedin_post
format: article
title: "How I Built an AI Employee in 48 Hours"
subtitle: "A hackathon journey from idea to execution"
---

# How I Built an AI Employee in 48 Hours

## The Challenge

Hackathon 0 presented an intriguing challenge: build an autonomous AI agent 
that can manage personal and business affairs 24/7.

## The Architecture

### Perception Layer
- Gmail Watcher: Monitors incoming emails
- WhatsApp Watcher: Tracks urgent messages
- FileSystem Watcher: Detects new files

### Reasoning Layer
- Qwen Code: AI reasoning engine
- Ralph Loop: Autonomous task completion
- Orchestrator: Coordinates all components

### Action Layer
- Browser Automation: LinkedIn posting
- Email API: Gmail integration
- MCP Servers: External actions

## The Results

✅ 4 watchers monitoring inputs continuously
✅ Auto-reply to emails with AI-generated responses
✅ Autonomous LinkedIn posting with content improvement
✅ Human-in-the-loop approval workflow
✅ Complete audit logging

## Lessons Learned

1. **Start Simple**: Begin with one watcher, one action
2. **Test Thoroughly**: Each component needs verification
3. **Human Oversight**: Always keep approval workflow
4. **Log Everything**: Audit trails are critical

## What's Next

- Odoo integration for accounting
- Weekly CEO briefings
- Cloud deployment for 24/7 operation

---

What's your experience with AI automation? Share in the comments! 👇

#AI #Automation #Hackathon #Innovation #Technology
```

---

## 📋 File Type Reference

| Type Field | Action | Folder | Approval Required |
|------------|--------|--------|-------------------|
| `type: linkedin_post` | Posts to LinkedIn | Drop/ | Auto-approved |
| `type: email` | Sends via Gmail | Drop/ or Inbox/ | Auto-approved |
| `type: email_draft` | Creates draft only | Drop/ | Manual review |
| `type: task` | Creates task in Needs_Action/ | Drop/ | Manual review |
| `type: file_drop` | Processes attached file | Drop/ | Manual review |

---

## 🎯 Complete Workflow

```
┌─────────────────────────────────────────────────────────────────┐
│                    DROP FOLDER WORKFLOW                         │
└─────────────────────────────────────────────────────────────────┘

1. CREATE FILE in Drop/
   │
   ▼
2. FILE DETECTED (type: linkedin_post or type: email)
   │
   ▼
3. AI ANALYSIS (Needs_Action/)
   │
   ├─► LinkedIn: Improve content, add hashtags
   └─► Email: Validate recipient, check safety
   │
   ▼
4. CREATE PLAN (Plans/)
   │
   ▼
5. AUTO-APPROVE (Approved/)
   │
   ├─► Safe content → Auto-approved
   └─► Suspicious → Pending_Approval (manual review)
   │
   ▼
6. EXECUTE ACTION
   │
   ├─► LinkedIn: Browser posts automatically
   └─► Email: Gmail API sends email
   │
   ▼
7. MOVE TO DONE (Done/)
   │
   └─► Status updated: posted/sent
   └─► Timestamp added
   └─► Screenshot saved (if applicable)
```

---

## ⚡ Quick Commands

```bash
# Process all files in Drop/
auto-employee.bat

# Process LinkedIn posts only
python scripts\auto_employee.py --linkedin

# Process emails only
python scripts\auto_employee.py --email

# Continuous monitoring
auto-employee-watch.bat 60
```

---

## 🔒 Security & .gitignore

This project includes a comprehensive `.gitignore` file to protect your sensitive data from being committed to Git.

### 🚫 What's Ignored (Never Committed)

| Category | Files/Folders | Reason |
|----------|---------------|--------|
| **Credentials** | `credentials.json`, `*.pickle` | Contains OAuth secrets |
| **Sessions** | `linkedin_session/`, `whatsapp_session/` | Browser cookies & auth tokens |
| **Environment** | `.env` | Contains passwords & API keys |
| **Logs** | `*.log`, `Logs/` | May contain sensitive data |
| **Working Folders** | `Needs_Action/`, `Pending_Approval/`, `Approved/` | Dynamic content |
| **Screenshots** | `*.png`, `*.jpg` | May show private info |
| **Cache** | `__pycache__/`, `*.pyc` | Python bytecode |

### ✅ What's Tracked (Committed to Git)

| Category | Files | Reason |
|----------|-------|--------|
| **Code** | `*.py`, `*.js` | Source code |
| **Documentation** | `*.md` | Guides and README |
| **Batch Files** | `*.bat` | Automation scripts |
| **Config Examples** | `.env.example` | Template for setup |
| **Vault Structure** | `Dashboard.md`, `Company_Handbook.md` | Core vault files |

### 📋 Create Your .env File

```bash
# Copy the example template
copy .env.example .env

# Edit .env with your credentials
# NEVER commit .env to Git!
```

**Template Location:** `.env.example` (safe to share, contains no secrets)

### 🔐 Best Practices

1. **Never share credentials** - Keep `credentials.json` private
2. **Use .env.example** - Share template, not actual values
3. **Clear sessions before sharing** - Use `switch-linkedin-account.bat`
4. **Review before committing** - Run `git status` to check what's tracked
5. **Rotate compromised secrets** - If accidentally committed, change passwords immediately

### 🧪 Check What's Tracked

```bash
# See what files Git will commit
git status

# See what's ignored
git status --ignored

# Preview .gitignore rules
git check-ignore -v <filename>
```

### Example 3: Continuous Monitoring

```bash
# Start continuous monitoring (checks every 60 seconds)
auto-employee-watch.bat

# Or with custom interval (30 seconds)
auto-employee-watch.bat 30
```

### Example 4: Process Drop Folder

```bash
# Process LinkedIn posts from Drop folder
python scripts\auto_employee.py --linkedin

# Process emails from Inbox folder
python scripts\auto_employee.py --email

# Run complete workflow
python scripts\auto_employee.py --full
```

---

## 🎯 Silver Tier Features

| Feature | Status | Description |
|---------|--------|-------------|
| **Gmail Integration** | ✅ | OAuth2 authentication, watcher, auto-reply, MCP server |
| **LinkedIn Integration** | ✅ | Browser automation, poster, session management, MCP skill |
| **WhatsApp Integration** | ✅ | Browser automation, watcher, urgent message detection |
| **FileSystem Watcher** | ✅ | File drop monitoring, auto-categorization |
| **MCP Servers** | ✅ | Email (JS + Python), Browser (Python), Odoo (JS) |
| **Human-in-the-Loop** | ✅ | Approval workflow with Pending_Approval folder |
| **CEO Briefing** | ✅ | Automated weekly summary generation |
| **Audit Logging** | ✅ | JSONL daily activity logs |
| **Ralph Loop** | ✅ | Autonomous task completion |
| **Scheduler** | ✅ | Periodic task scheduling |
| **Orchestrator** | ✅ | Continuous automation cycles |

---

## 🔧 Troubleshooting

### Gmail Watcher Not Working

```bash
# Check credentials
ls AI_Employee_Vault/scripts/credentials/

# Re-authenticate
python scripts\authenticate_gmail.py

# Test connection
python scripts\gmail_watcher.py --vault ./AI_Employee_Vault --test
```

### LinkedIn Session Expired

```bash
# Re-authenticate
python scripts\linkedin_poster.py --setup

# Test connection
python scripts\linkedin_poster.py --test
```

### WhatsApp QR Code Not Scanning

```bash
# Clear session and re-authenticate
rmdir /s /q AI_Employee_Vault\whatsapp_session
python scripts\whatsapp_watcher.py --vault ./AI_Employee_Vault --setup
```

### Python Not Found

```bash
# Install Python 3.10+ from python.org
# Add Python to PATH during installation
# Restart command prompt
```

### Missing Dependencies

```bash
cd AI_Employee_Vault
install_deps.bat
```

### Playwright Browser Issues

```bash
# Reinstall Playwright browsers
python -m playwright install chromium

# Or use the batch file
install_browser.bat
```

---

## 📊 Folder Status Meanings

| Folder | Icon | Status | Who Acts |
|--------|------|--------|----------|
| **Drop/** | 📥 | New files | Qwen Code detects |
| **Inbox/** | 📧 | New emails | Qwen Code processes |
| **Needs_Action/** | 🔍 | AI analysis | Qwen Code analyzes |
| **Plans/** | 📋 | AI plans | Qwen Code creates |
| **Pending_Approval/** | ⏳ | Human review | **Human reviews** |
| **Approved/** | ✅ | Ready to execute | Scripts execute |
| **Rejected/** | ❌ | Rejected items | Archive |
| **Done/** | ✔️ | Completed | Archive |

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| **`Personal AI Employee Hackathon 0_...md`** | Main hackathon documentation |
| **`QWEN.md`** | Qwen Code context and configuration |
| **`AI_Employee_Vault/AUTO_EMPLOYEE_GUIDE.md`** | Auto Employee usage guide |
| **`AI_Employee_Vault/QWEN_CODE_AUTOMATED_WORKFLOW.md`** | Qwen Code automation workflow |
| **`AI_Employee_Vault/COMPLETE_FIX.md`** | LinkedIn posting fixes |
| **`.qwen/skills/*/SKILL.md`** | Individual skill documentation |

---

## 🎯 Hackathon Tiers

| Tier | Status | Features |
|------|--------|----------|
| **Bronze** | ✅ Complete | Dashboard + 1 Watcher + Claude integration |
| **Silver** | ✅ Complete | 4 Watchers + MCP servers + HITL + Briefings |
| **Gold** | ⏳ Pending | Full integration + Odoo + Ralph loop + Weekly audit |
| **Platinum** | ⏳ Pending | Cloud deployment + specialization + A2A upgrade |

---

## 📈 Next Steps

1. **Test Silver Tier**: Run all watchers and verify integration
2. **Complete Gold Tier**: Add Odoo integration and weekly audits
3. **Deploy to Cloud**: Set up cloud infrastructure for 24/7 operation
4. **Specialize**: Customize for specific business use case

---

## 🤝 Support & Resources

- **Main Documentation**: `Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md`
- **Qwen Context**: `QWEN.md`
- **Gmail Setup**: `AI_Employee_Vault/GMAIL_SETUP.md`
- **Skills**: `.qwen/skills/*/SKILL.md`
- **Playwright MCP**: `.qwen/skills/browsing-with-playwright/SKILL.md`

---

**Last Updated**: 2026-03-26  
**Version**: Silver Tier 1.0  
**Status**: Production Ready  
**Hackathon**: Personal AI Employee Hackathon 0

---

## 🚀 Quick Command Reference

```bash
# Installation
install_deps.bat
install_browser.bat

# Authentication
setup-gmail.bat
python scripts\linkedin_poster.py --setup
python scripts\whatsapp_watcher.py --vault ./AI_Employee_Vault --setup

# Account Switching
switch-linkedin-account.bat              # Switch LinkedIn account (easy)
clear-linkedin-session.bat               # Clear LinkedIn session only
python scripts\clear_linkedin_session.py --reauth  # Clear & re-authenticate

# Run Automation
auto-employee.bat                        # One-time workflow
auto-employee-watch.bat                  # Continuous monitoring
run-ai-employee.bat                      # Full AI employee loop
mcp-post-linkedin.bat                    # Post via MCP skill

# Create Files in Drop/
# - LinkedIn posts: type: linkedin_post
# - Emails: type: email
# Then run: auto-employee.bat

# Manual Scripts
python scripts\auto_employee.py --full
python scripts\gmail_watcher.py --continuous
python scripts\whatsapp_watcher.py --vault ./AI_Employee_Vault
python scripts\filesystem_watcher.py --vault ./AI_Employee_Vault --watch ~/Downloads

# MCP Servers
node mcp_servers\email_mcp.js
node mcp_servers\odoo_mcp.js
python AI_Employee_Vault\mcp_servers\browser_mcp_server.py

# Git & Security
git status                               # Check what's tracked
git status --ignored                     # Check what's ignored
git check-ignore -v <filename>           # Check why file is ignored
```
