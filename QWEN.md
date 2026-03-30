# Personal AI Employee (Digital FTE) Project

## Project Overview

This repository contains a **Personal AI Employee** system—a local-first, autonomous AI agent that acts as a "Digital Full-Time Equivalent (FTE)" to manage personal and business affairs 24/7. The system uses **Claude Code** as the reasoning engine, **Obsidian** as the knowledge base/dashboard, and lightweight **Python Watcher scripts** to monitor external inputs (Gmail, WhatsApp, filesystems).

### Core Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    OBSIDIAN VAULT (GUI/Memory)              │
│  Dashboard.md | Business_Goals.md | /Needs_Action | /Done   │
└─────────────────────────────────────────────────────────────┘
                           ↑ ↓ reads/writes
┌─────────────────────────────────────────────────────────────┐
│              CLAUDE CODE (Reasoning Engine)                 │
│         Ralph Wiggum Loop for autonomous task completion    │
└─────────────────────────────────────────────────────────────┘
                           ↑ ↓ MCP servers
┌─────────────────────────────────────────────────────────────┐
│                    EXTERNAL SYSTEMS                         │
│  Gmail | WhatsApp | Bank APIs | Social Media | Odoo (ERP)  │
└─────────────────────────────────────────────────────────────┘
                           ↑ monitors
┌─────────────────────────────────────────────────────────────┐
│              PYTHON WATCHERS (Sensory Layer)                │
│  gmail_watcher.py | whatsapp_watcher.py | filesystem_watcher│
└─────────────────────────────────────────────────────────────┘
```

### Key Concepts

- **Digital FTE**: An AI agent priced and scoped like a human employee but works 24/7 at ~10% of the cost
- **Watchers**: Background Python scripts that monitor inputs and create `.md` action files in `/Needs_Action`
- **Ralph Wiggum Loop**: A Stop hook pattern that keeps Claude iterating until tasks are complete
- **Human-in-the-Loop (HITL)**: Sensitive actions require approval via file movement (`/Pending_Approval` → `/Approved`)
- **MCP Servers**: Model Context Protocol servers provide "hands" for external actions (email, browser, payments)

## Project Structure

```
hackathon0-Personal-AI-Employee-FTEs/
├── Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md  # Main blueprint
├── skills-lock.json              # Qwen skills configuration
├── QWEN.md                       # This file - project context
├── .gitattributes                # Git text normalization
└── .qwen/
    └── skills/
        └── browsing-with-playwright/  # Browser automation skill
            ├── SKILL.md
            ├── references/
            │   └── playwright-tools.md
            └── scripts/
                ├── mcp-client.py
                ├── start-server.sh
                ├── stop-server.sh
                └── verify.py
```

## Technologies & Tools

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Reasoning Engine** | Claude Code | Primary AI agent for decision-making |
| **Knowledge Base** | Obsidian (Markdown) | Dashboard, memory, task tracking |
| **Automation** | Python 3.13+ | Watcher scripts, orchestration |
| **Web Automation** | Playwright MCP | Browser automation for web tasks |
| **External Integration** | MCP Servers | Email, browser, calendar, payments |
| **Version Control** | Git / GitHub Desktop | Vault synchronization |
| **ERP Integration** | Odoo Community (optional) | Accounting, invoicing |

## Building and Running

### Prerequisites

```bash
# Required software
- Claude Code (active subscription)
- Obsidian v1.10.6+
- Python 3.13+
- Node.js v24+ LTS
- GitHub Desktop (optional)
```

### Setup Steps

1. **Create Obsidian Vault**:
   ```bash
   mkdir AI_Employee_Vault
   cd AI_Employee_Vault
   mkdir Inbox Needs_Action Done Pending_Approval Approved Plans Updates
   ```

2. **Initialize Python Environment** (using UV):
   ```bash
   uv init
   uv add watchdog google-api-python-client playwright
   ```

3. **Configure MCP Servers**:
   ```json
   // ~/.config/claude-code/mcp.json
   {
     "servers": [
       {
         "name": "browser",
         "command": "npx",
         "args": ["@playwright/mcp@latest"],
         "env": {"HEADLESS": "true"}
       }
     ]
   }
   ```

4. **Start Playwright MCP Server**:
   ```bash
   # From .qwen/skills/browsing-with-playwright/
   bash scripts/start-server.sh
   
   # Verify
   python3 scripts/verify.py
   ```

5. **Create Core Obsidian Files**:
   - `Dashboard.md` - Real-time summary
   - `Business_Goals.md` - Objectives and metrics
   - `Company_Handbook.md` - Rules of engagement

### Running the AI Employee

```bash
# Start a watcher (example: Gmail)
python gmail_watcher.py &

# Run Claude Code with Ralph Wiggum loop
claude --prompt "Process all files in /Needs_Action"

# Or use Ralph Wiggum pattern for autonomous completion
/ralph-loop "Process all files in /Needs_Action, move to /Done when complete" \
  --completion-promise "TASK_COMPLETE" \
  --max-iterations 10
```

### Scheduled Operations

```bash
# Linux/Mac: Daily briefing at 8 AM
0 8 * * * claude --prompt "Generate Monday Morning CEO Briefing"

# Windows Task Scheduler:
schtasks /create /tn "AI_Briefing" /tr "claude --prompt 'Generate Briefing'" /sc daily /st 08:00
```

## Development Conventions

### File Naming Patterns

| Pattern | Purpose |
|---------|---------|
| `EMAIL_{id}.md` | Gmail watcher output |
| `WHATSAPP_{id}.md` | WhatsApp watcher output |
| `FILE_{name}.md` | Filesystem drop output |
| `PAYMENT_{recipient}_{date}.md` | Payment approval requests |
| `PLAN_{task}_{date}.md` | Claude-generated plans |
| `{date}_{Day}_Briefing.md` | Generated CEO briefings |

### Markdown Frontmatter Schema

All action files use YAML frontmatter:

```yaml
---
type: email  # or: whatsapp, file_drop, approval_request, payment
from: sender@example.com
subject: Invoice Request
received: 2026-01-07T10:30:00Z
priority: high  # or: normal, low
status: pending  # or: in_progress, completed, approved, rejected
---
```

### Human-in-the-Loop Pattern

For sensitive actions (payments, approvals):

1. Claude creates file in `/Pending_Approval/`
2. User reviews and moves to `/Approved/` or `/Rejected/`
3. Orchestrator executes action only for approved files

### Watcher Development Pattern

```python
from base_watcher import BaseWatcher

class MyWatcher(BaseWatcher):
    def check_for_updates(self) -> list:
        # Return list of new items to process
        pass
    
    def create_action_file(self, item) -> Path:
        # Create .md file in Needs_Action folder
        pass
    
    def run(self):
        # Inherited from BaseWatcher - runs continuous loop
        pass
```

## Testing Practices

### Verification Commands

```bash
# Check Playwright MCP server
python3 scripts/verify.py

# Check watcher processes
pgrep -f "_watcher.py"

# Test Claude Code connection
claude --version
```

### Integration Testing

1. Create test file in `/Needs_Action/`
2. Run Claude with test prompt
3. Verify file moves to `/Done/` with expected content
4. Check Dashboard.md updated correctly

## Project Tiers (Hackathon Goals)

| Tier | Requirements | Estimated Time |
|------|--------------|----------------|
| **Bronze** | Obsidian vault, 1 watcher, Claude reading/writing | 8-12 hours |
| **Silver** | 2+ watchers, MCP server, HITL workflow, scheduling | 20-30 hours |
| **Gold** | Full integration, Odoo, multiple MCPs, Ralph Wiggum loop | 40+ hours |
| **Platinum** | Cloud deployment, Cloud/Local split, A2A sync | 60+ hours |

## Key Resources

- **Main Blueprint**: `Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md`
- **Playwright Skill**: `.qwen/skills/browsing-with-playwright/SKILL.md`
- **Ralph Wiggum Pattern**: https://github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum
- **Agent Skills Docs**: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
- **Weekly Meeting**: Wednesdays 10:00 PM PKT on Zoom (link in main doc)

## Common Workflows

### Email Triage Workflow

1. Gmail Watcher detects unread important emails
2. Creates `EMAIL_{id}.md` in `/Needs_Action/`
3. Claude reads, drafts reply, saves to `/Pending_Approval/`
4. User approves → MCP sends email
5. File moved to `/Done/`

### Weekly Business Audit

1. Scheduled trigger (Sunday night)
2. Claude reads `Business_Goals.md`, `/Done/` folder, bank transactions
3. Generates `{date}_Monday_Briefing.md` with:
   - Revenue summary
   - Bottleneck analysis
   - Proactive suggestions (cost optimization, etc.)

### Payment Processing

1. Finance Watcher detects transaction
2. Claude categorizes, flags if > $500
3. If flag: creates `PAYMENT_{recipient}_{date}.md` in `/Pending_Approval/`
4. User approves → MCP executes payment
5. Updates `Accounting/Current_Month.md`

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Watcher not detecting items | Check credentials, API quotas, selector paths |
| Claude exits prematurely | Use Ralph Wiggum Stop hook |
| MCP server not responding | Restart: `stop-server.sh && start-server.sh` |
| Browser context lost | Ensure `--shared-browser-context` flag is set |
| Vault sync conflicts | Use claim-by-move rule for `/In_Progress/` |

## Security Notes

- **Never commit secrets**: `.env`, tokens, banking credentials excluded from Git
- **Vault sync**: Only markdown/state files sync; secrets stay local
- **WhatsApp automation**: Be aware of WhatsApp's terms of service
- **Payment actions**: Always require HITL approval
