# Personal AI Employee (Digital FTE) - Project Context

## Project Overview

This is a **hackathon project** for building a **Personal AI Employee** (also called "Digital FTE" - Full-Time Equivalent). The project creates an autonomous AI agent that manages personal and business affairs 24/7 using:

- **Claude Code** as the reasoning/execution engine
- **Obsidian** (Markdown) as the knowledge base and dashboard GUI
- **Python "Watcher" scripts** for monitoring inputs (Gmail, WhatsApp, filesystem)
- **MCP (Model Context Protocol) servers** for external actions (browser automation, email, payments)

### Core Architecture: Perception → Reasoning → Action

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   WATCHERS      │────▶│  CLAUDE CODE     │────▶│   MCP SERVERS   │
│   (Senses)      │     │  (Brain)         │     │   (Hands)       │
│ - Gmail         │     │  - Reads tasks   │     │ - Browser       │
│ - WhatsApp      │     │  - Creates plans │     │ - Email         │
│ - Filesystem    │     │  - Ralph Loop    │     │ - Payments      │
└─────────────────┘     └──────────────────┘     └─────────────────┘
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

### Key Concepts

- **Watchers**: Lightweight Python scripts that monitor inputs and create `.md` files in `/Needs_Action` folder
- **Ralph Wiggum Loop**: A Stop hook pattern that keeps Claude iterating until tasks are complete
- **Human-in-the-Loop**: Sensitive actions require approval (files moved to `/Approved` folder)
- **CEO Briefing**: Autonomous weekly audit generating business reports

## Project Structure

```
personal-ai-employee-FTE/
├── Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md  # Main documentation
├── skills-lock.json          # Installed skills registry
├── QWEN.md                   # This file
└── .qwen/
    └── skills/
        └── browsing-with-playwright/  # Browser automation skill
            ├── SKILL.md               # Skill documentation
            ├── references/
            │   └── playwright-tools.md  # MCP tool schemas
            └── scripts/
                ├── mcp-client.py      # Universal MCP client (HTTP + stdio)
                ├── start-server.sh    # Start Playwright MCP server
                ├── stop-server.sh     # Stop Playwright MCP server
                └── verify.py          # Server health check
```

## Building and Running

### Prerequisites

| Component | Version | Purpose |
|-----------|---------|---------|
| Claude Code | Active subscription | Primary reasoning engine |
| Obsidian | v1.10.6+ | Knowledge base & dashboard |
| Python | 3.13+ | Watcher scripts & orchestration |
| Node.js | v24+ LTS | MCP servers |
| GitHub Desktop | Latest | Version control |

### Playwright MCP Server (Browser Automation)

```bash
# Start the server
bash .qwen/skills/browsing-with-playwright/scripts/start-server.sh

# Verify it's running
python .qwen/skills/browsing-with-playwright/scripts/verify.py

# Stop the server
bash .qwen/skills/browsing-with-playwright/scripts/stop-server.sh
```

### MCP Client Usage

```bash
# List available tools
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py list -u http://localhost:8808

# Call a tool (navigate to URL)
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py call \
  -u http://localhost:8808 \
  -t browser_navigate \
  -p '{"url": "https://example.com"}'

# Take a screenshot
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py call \
  -u http://localhost:8808 \
  -t browser_take_screenshot \
  -p '{"type": "png", "fullPage": true}'
```

### Ralph Wiggum Loop (Autonomous Task Completion)

```bash
# Start a Ralph loop for autonomous task execution
/ralph-loop "Process all files in /Needs_Action, move to /Done when complete" \
  --completion-promise "TASK_COMPLETE" \
  --max-iterations 10
```

## Development Conventions

### Folder Structure (Obsidian Vault)

```
Vault/
├── Dashboard.md              # Real-time summary
├── Company_Handbook.md       # Rules of engagement
├── Business_Goals.md         # Q1/Q2 objectives
├── Inbox/                    # Raw incoming items
├── Needs_Action/             # Pending tasks (Watcher output)
├── In_Progress/<agent>/      # Claimed tasks
├── Pending_Approval/         # Awaiting human approval
├── Approved/                 # Approved actions (triggers MCP)
├── Done/                     # Completed tasks
└── Briefings/                # CEO briefings (generated)
```

### Watcher Script Pattern

All Watchers inherit from `BaseWatcher`:

```python
from base_watcher import BaseWatcher

class MyWatcher(BaseWatcher):
    def check_for_updates(self) -> list:
        # Return list of new items to process
        pass

    def create_action_file(self, item) -> Path:
        # Create .md file in Needs_Action folder
        pass
```

### Human-in-the-Loop Approval

For sensitive actions, Claude creates an approval request:

```markdown
---
type: approval_request
action: payment
amount: 500.00
recipient: Client A
status: pending
---

## To Approve
Move this file to /Approved folder.

## To Reject
Move this file to /Rejected folder.
```

## Available MCP Tools (Playwright)

| Tool | Purpose |
|------|---------|
| `browser_navigate` | Navigate to URL |
| `browser_snapshot` | Get accessibility snapshot (element refs) |
| `browser_click` | Click element |
| `browser_type` | Type text into field |
| `browser_fill_form` | Fill multiple fields |
| `browser_take_screenshot` | Capture screenshot |
| `browser_evaluate` | Execute JavaScript |
| `browser_run_code` | Run Playwright code snippet |
| `browser_wait_for` | Wait for text/time |
| `browser_close` | Close browser |

See `.qwen/skills/browsing-with-playwright/references/playwright-tools.md` for full schema documentation.

## Hackathon Tiers

| Tier | Requirements | Time |
|------|--------------|------|
| **Bronze** | Obsidian dashboard + 1 Watcher + Claude integration | 8-12 hrs |
| **Silver** | 2+ Watchers + MCP server + HITL approval | 20-30 hrs |
| **Gold** | Full integration + Odoo + Ralph loop + Weekly audit | 40+ hrs |
| **Platinum** | Cloud deployment + specialization + A2A upgrade | 60+ hrs |

## Key Resources

- **Main Documentation**: `Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md`
- **Playwright Skill**: `.qwen/skills/browsing-with-playwright/SKILL.md`
- **Ralph Wiggum Pattern**: [GitHub Reference](https://github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum)
- **Agent Skills**: [Claude Docs](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
- **MCP Servers**: [Model Context Protocol](https://github.com/anthropics/claude-code/tree/main/.claude/plugins)

## Bronze Tier Status: ✅ COMPLETE

The Bronze Tier implementation is complete and verified. All components are working:

| Component | Status | Location |
|-----------|--------|----------|
| Dashboard.md | ✓ | `AI_Employee_Vault/Dashboard.md` |
| Company_Handbook.md | ✓ | `AI_Employee_Vault/Company_Handbook.md` |
| Business_Goals.md | ✓ | `AI_Employee_Vault/Business_Goals.md` |
| Folder Structure | ✓ | `AI_Employee_Vault/{Inbox,Needs_Action,Done,Drop}` |
| Base Watcher | ✓ | `AI_Employee_Vault/scripts/base_watcher.py` |
| File System Watcher | ✓ | `AI_Employee_Vault/scripts/filesystem_watcher.py` |
| Orchestrator | ✓ | `AI_Employee_Vault/scripts/orchestrator.py` |
| Verification | ✓ | `python scripts/verify_bronze.py` |

### Quick Start Commands

```bash
# Verify Bronze Tier
cd AI_Employee_Vault
python scripts/verify_bronze.py

# Start file monitoring (Terminal 1)
start-watcher.bat

# Process tasks with Claude Code (Terminal 2)
process-tasks.bat
```

## Wednesday Research Meetings

- **When**: Every Wednesday at 10:00 PM
- **Zoom**: [Join Meeting](https://us06web.zoom.us/j/87188707642?pwd=a9XloCsinvn1JzICbPc2YGUvWTbOTr.1)
- **YouTube**: [Panaversity Channel](https://www.youtube.com/@panaversity)
