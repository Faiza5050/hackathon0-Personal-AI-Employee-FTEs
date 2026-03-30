# AI Employee - Bronze Tier Implementation

## Overview

This is the **Bronze Tier** (Foundation) implementation of the Personal AI Employee system. It provides the minimum viable deliverable as specified in the hackathon requirements.

## What's Included

### ✅ Bronze Tier Deliverables

- [x] **Obsidian Vault** with `Dashboard.md` and `Company_Handbook.md`
- [x] **One Working Watcher** - File System Watcher (monitors `/Inbox` folder)
- [x] **Claude Code Integration** - Orchestrator triggers Claude to process files
- [x] **Basic Folder Structure** - `/Inbox`, `/Needs_Action`, `/Done`
- [x] **Agent Skills Ready** - All functionality designed for Agent Skills conversion

## Folder Structure

```
hackathon0-Personal-AI-Employee-FTEs/
├── AI_Employee_Vault/          # Obsidian Vault
│   ├── Dashboard.md            # Real-time status dashboard
│   ├── Company_Handbook.md     # Rules of engagement
│   ├── Inbox/                  # Drop files here for processing
│   ├── Needs_Action/           # Action files created by watchers
│   ├── Done/                   # Completed tasks archived here
│   ├── Pending_Approval/       # Awaiting human approval
│   ├── Plans/                  # Multi-step task plans
│   ├── Briefings/              # CEO briefings
│   └── Accounting/             # Financial records
├── watchers/
│   ├── base_watcher.py         # Base class for all watchers
│   ├── filesystem_watcher.py   # Bronze tier watcher
│   └── requirements.txt        # Python dependencies
├── orchestrator.py             # Claude Code trigger
└── BRONZE_README.md            # This file
```

## Quick Start

### 1. Install Python Dependencies

```bash
cd watchers
pip install -r requirements.txt
```

### 2. Start the Filesystem Watcher

```bash
# From the project root directory
python watchers/filesystem_watcher.py

# Or with custom vault path
python watchers/filesystem_watcher.py /path/to/AI_Employee_Vault
```

Keep this running in a terminal window. It monitors the `/Inbox` folder.

### 3. Drop a File for Processing

In a new terminal or using File Explorer:
- Copy or create any file in `AI_Employee_Vault/Inbox/`
- The watcher will automatically create an action file in `Needs_Action/`

### 4. Process with Claude Code

```bash
# Stop the watcher (Ctrl+C) or open new terminal
python orchestrator.py --process
```

This triggers Claude Code to:
- Read all files in `/Needs_Action`
- Process and categorize them
- Move completed files to `/Done`
- Update `Dashboard.md`

## How It Works

### Workflow Diagram

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   Drop      │────▶│  Filesystem  │────▶│ Needs_Action│
│   File      │     │   Watcher    │     │   Folder    │
└─────────────┘     └──────────────┘     └─────────────┘
                                                  │
                                                  ▼
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│  Dashboard  │◀────│  Claude Code │◀────│  Orchestrator│
│   Updated   │     │  Processing  │     │   Trigger   │
└─────────────┘     └──────────────┘     └─────────────┘
```

### Step-by-Step

1. **User drops file** in `AI_Employee_Vault/Inbox/`
2. **Filesystem Watcher** detects the new file
3. **Watcher creates** `.md` action file in `Needs_Action/` with metadata
4. **Orchestrator** triggers Claude Code with processing prompt
5. **Claude Code** reads, processes, and moves file to `Done/`
6. **Dashboard** is updated with completion status

## Testing the Bronze Tier

### Test 1: File Drop Processing

1. Create a test file:
   ```bash
   echo "This is a test document for processing" > AI_Employee_Vault/Inbox/test_document.txt
   ```

2. Wait 2-3 seconds for the watcher to detect it

3. Check `AI_Employee_Vault/Needs_Action/` - you should see:
   - `test_document.txt` (copied file)
   - `FILE_YYYYMMDD_HHMMSS_test_document.txt.md` (action file)

4. Run the orchestrator:
   ```bash
   python orchestrator.py --process
   ```

5. Check `AI_Employee_Vault/Done/` for processed files

### Test 2: Dashboard Updates

1. Open `Dashboard.md` before processing
2. Run the orchestrator
3. Check `Dashboard.md` - the "Last AI Employee Activity" line should be updated

## Configuration

### Watcher Settings

Edit `watchers/filesystem_watcher.py` to customize:

```python
# Check interval (seconds) - for non-watchdog mode
check_interval = 5

# File types to prioritize
priority_extensions = ['.pdf', '.docx', '.xlsx']
```

### Orchestrator Settings

Edit `orchestrator.py` to customize:

```python
# Max Ralph Wiggum iterations
max_iterations = 10

# Daemon mode check interval
check_interval = 30
```

## Commands Reference

### Watcher Commands

```bash
# Start filesystem watcher
python watchers/filesystem_watcher.py

# Start with custom vault path
python watchers/filesystem_watcher.py /path/to/vault

# Run single check (testing)
python -c "from watchers.filesystem_watcher import FilesystemWatcher; w = FilesystemWatcher('AI_Employee_Vault'); print(f'Found {w.run_once()} items')"
```

### Orchestrator Commands

```bash
# Process pending files
python orchestrator.py --process

# Generate CEO briefing
python orchestrator.py --briefing

# Run in daemon mode (continuous)
python orchestrator.py --daemon

# Custom check interval
python orchestrator.py --daemon --interval 60
```

## Troubleshooting

### Watcher Not Detecting Files

1. Check the watcher is running: Look for "Starting FilesystemWatcher" message
2. Verify Inbox path: `AI_Employee_Vault/Inbox/` must exist
3. Check logs: `AI_Employee_Vault/Logs/FilesystemWatcher.log`

### Claude Code Not Found

```bash
# Check installation
claude --version

# If not found, install Claude Code:
# Visit: https://claude.com/product/claude-code
```

### Files Not Moving to Done

1. Check Claude Code processed successfully
2. Review action file format in `Needs_Action/`
3. Ensure proper YAML frontmatter exists

## Next Steps (Silver Tier)

To upgrade to Silver Tier, add:

1. **Gmail Watcher** - Monitor Gmail for important emails
2. **WhatsApp Watcher** - Monitor WhatsApp for urgent messages
3. **MCP Server** - Enable sending emails/actions
4. **HITL Workflow** - Approval system for sensitive actions
5. **Scheduling** - Cron/Task Scheduler integration

## Agent Skills Conversion

All functionality should be converted to [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview):

```markdown
# Skill: file-processor
description: Process files dropped in AI Employee vault

## Commands
- check_inbox: Check for new files
- create_action_file: Create action file with metadata
- process_with_claude: Trigger Claude Code processing
- update_dashboard: Update Dashboard.md status
```

## Success Criteria (Bronze Tier)

- [x] Vault has `Dashboard.md` and `Company_Handbook.md`
- [x] Filesystem watcher detects new files in `/Inbox`
- [x] Action files created in `/Needs_Action` with proper metadata
- [x] Claude Code can read and process files
- [x] Completed files moved to `/Done`
- [x] Dashboard updated after processing

---

**Hackathon Status:** Bronze Tier Complete ✅

**Next Goal:** Silver Tier - Add Gmail/WhatsApp watchers + MCP integration
