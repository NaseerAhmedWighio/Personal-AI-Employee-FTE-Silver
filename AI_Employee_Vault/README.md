# AI Employee Vault - Qwen Code Edition

Your Personal AI Employee workspace. This Obsidian vault serves as the brain and memory for your autonomous AI assistant powered by **Qwen Code**.

## Quick Start

### 1. Install Dependencies

```bash
cd scripts
pip install -r requirements.txt
```

### 2. Start the File System Watcher

```bash
# Terminal 1: Start the watcher
.\start-watcher.bat
# OR
python scripts/filesystem_watcher.py
```

### 3. Process Tasks

```bash
# Terminal 2: Run the orchestrator
.\process-tasks.bat
# OR
python scripts/orchestrator.py . --auto
```

### 4. Drop Files for Processing

Simply drag-and-drop files into the `Drop/` folder. The Watcher will:
1. Detect the new file
2. Create an action file in `Needs_Action/`
3. Qwen Code will process it when invoked

## Folder Structure

```
AI_Employee_Vault/
├── Dashboard.md          # Real-time status dashboard
├── Company_Handbook.md   # Rules of engagement
├── Business_Goals.md     # Q1 2026 objectives
├── Inbox/                # Raw incoming items
├── Drop/                 # Drag-and-drop files here
├── Needs_Action/         # Pending tasks (auto-created by Watchers)
├── Plans/                # Multi-step task plans
├── Pending_Approval/     # Awaiting your approval (HITL)
├── Approved/             # Approved actions ready to execute
├── Rejected/             # Rejected actions
├── Done/                 # Completed tasks archive
├── Briefings/            # CEO briefings (generated)
├── Accounting/           # Financial records
├── Logs/                 # Audit logs (JSONL format)
└── scripts/              # Python scripts
    ├── base_watcher.py       # Base class for all watchers
    ├── filesystem_watcher.py # File drop monitoring
    ├── orchestrator.py       # Main task orchestrator
    ├── ralph_loop.py         # Autonomous completion loop
    ├── ceo_briefing.py       # Weekly briefing generator
    └── requirements.txt      # Python dependencies
```

## Complete Workflow

### Step 1: Perception (Watcher)
- File dropped or event detected
- Action file created in `Needs_Action/`

### Step 2: Reasoning (Qwen Code)
- Orchestrator invokes Qwen Code
- Qwen reads task and analyzes
- Creates `Plan.md` for multi-step tasks

### Step 3: Action (Qwen + MCP)
- Qwen executes autonomous actions
- Creates approval requests for sensitive actions
- Moves to `/Pending_Approval` if approval needed

### Step 4: Human-in-the-Loop (HITL)
- User reviews approval requests
- Moves file to `/Approved` or `/Rejected`

### Step 5: Completion
- Approved actions executed
- Files moved to `/Done`
- Audit log created
- Dashboard updated

## Batch Commands

| Command | Description |
|---------|-------------|
| `.\start-watcher.bat` | Start file system watcher |
| `.\process-tasks.bat` | Process pending tasks with Qwen |
| `.\ralph-loop.bat` | Autonomous completion loop |
| `.\generate-briefing.bat` | Generate CEO weekly briefing |

## Python Commands

| Command | Description |
|---------|-------------|
| `python scripts/filesystem_watcher.py` | Start file drop monitoring |
| `python scripts/orchestrator.py . --auto` | Auto-process tasks |
| `python scripts/ralph_loop.py . --max-iterations 10` | Ralph loop |
| `python scripts/ceo_briefing.py .` | Generate briefing |

## Bronze Tier Deliverables

- [x] Obsidian vault with Dashboard.md and Company_Handbook.md
- [x] One working Watcher script (File System monitoring)
- [x] Qwen Code integration via orchestrator
- [x] Basic folder structure: /Inbox, /Needs_Action, /Done
- [x] Audit logging
- [x] Human-in-the-Loop approval workflow

## Usage Examples

### Process a Document

1. Drop a PDF into the `Drop/` folder
2. Watcher creates action file in `Needs_Action/`
3. Run: `.\process-tasks.bat`
4. Qwen Code processes the document
5. File moved to `Done/` when complete

### Manual Task Creation

Create a file directly in `Needs_Action/`:

```markdown
---
type: manual_task
priority: high
created: 2026-03-23T10:00:00Z
---

## Task: Review Q1 Budget

Please review the attached budget spreadsheet and categorize expenses.

### Suggested Actions
- [ ] Categorize all expenses
- [ ] Flag unusual transactions
- [ ] Generate summary report
```

### Human-in-the-Loop Approval

For sensitive actions (payments > $500, new contacts, etc.):

1. Qwen creates approval file in `Pending_Approval/`
2. User reviews and moves to `Approved/`
3. Orchestrator executes approved action
4. File moved to `Done/`

### Autonomous Loop (Ralph Wiggum)

For complex multi-step tasks:

```bash
.\ralph-loop.bat
```

This keeps Qwen iterating until all tasks are complete.

### Weekly CEO Briefing

Generate Monday morning briefing:

```bash
.\generate-briefing.bat
```

Analyzes completed tasks, subscriptions, and business metrics.

## Next Steps (Silver Tier)

- [ ] Add Gmail Watcher for email monitoring
- [ ] Add WhatsApp Watcher for message monitoring
- [ ] Implement MCP server for external actions (email, browser)
- [ ] Add scheduled tasks (Task Scheduler)
- [ ] Implement Agent Skills

## Next Steps (Gold Tier)

- [ ] Odoo accounting integration via MCP
- [ ] Social media posting (Facebook, Instagram, Twitter)
- [ ] Multiple MCP servers
- [ ] Error recovery and graceful degradation
- [ ] Comprehensive audit logging

## Troubleshooting

### Watcher not detecting files
- Ensure the `Drop/` folder exists
- Check that watchdog is installed: `pip install watchdog`
- Verify the watcher is running (check logs)

### Qwen Code not found
- Install Qwen Code: `npm install -g @anthropic/qwen-code` (or equivalent)
- Add npm to PATH: `setx PATH "%PATH%;C:\Users\<YourName>\AppData\Roaming\npm"`
- Restart terminal after PATH update

### Permission errors
- Ensure you have write access to the vault folder
- Run scripts with appropriate permissions

### Tasks not moving to Done
- Check Qwen Code output for errors
- Verify task files are properly formatted
- Check audit logs in `Logs/` folder

### Approval workflow not working
- Ensure `Pending_Approval/` and `Approved/` folders exist
- Move approval files manually to test
- Check orchestrator logs for HITL processing

---

*Built for Personal AI Employee Hackathon 0 - Qwen Code Edition*
