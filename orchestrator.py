"""
AI Employee Orchestrator

Triggers Qwen Code to process files in Needs_Action folder and update the Dashboard.
This is the "Brain" coordinator for the AI Employee system.

Usage:
    python orchestrator.py [vault_path] [--process] [--briefing] [--daemon]

Commands:
    --process     Process all files in Needs_Action
    --briefing    Generate CEO briefing
    --daemon      Run continuously, processing files as they appear
"""

import sys
import os
import subprocess
import argparse
from pathlib import Path
from datetime import datetime
import re


class Orchestrator:
    """
    Orchestrates Claude Code operations for the AI Employee.
    """
    
    def __init__(self, vault_path: str):
        """
        Initialize the orchestrator.
        
        Args:
            vault_path: Path to the Obsidian vault root
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done = self.vault_path / 'Done'
        self.dashboard = self.vault_path / 'Dashboard.md'
        self.plans = self.vault_path / 'Plans'
        
        # Ensure directories exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.done.mkdir(parents=True, exist_ok=True)
        self.plans.mkdir(parents=True, exist_ok=True)
    
    def get_pending_files(self) -> list:
        """
        Get list of pending action files in Needs_Action.
        
        Returns:
            list: List of Path objects for pending files
        """
        if not self.needs_action.exists():
            return []
        
        # Get all .md files in Needs_Action
        files = [f for f in self.needs_action.iterdir() if f.suffix == '.md']
        return sorted(files, key=lambda f: f.stat().st_mtime)
    
    def process_files(self, max_iterations: int = 10) -> bool:
        """
        Process all files in Needs_Action using Qwen Code.

        Args:
            max_iterations: Maximum Ralph Wiggum loop iterations

        Returns:
            bool: True if processing completed successfully
        """
        pending = self.get_pending_files()

        if not pending:
            print('No pending files to process.')
            return True

        print(f'Found {len(pending)} file(s) to process')

        # Build Qwen Code prompt
        prompt = self._build_process_prompt()

        # Check if Qwen Code is available
        if not self._check_qwen_code():
            print('Warning: Qwen Code not found in PATH.')
            print('Please install Qwen Code or run manually with the prompt below:')
            print()
            print(prompt)
            return False

        # Run Qwen Code with the prompt
        print(f'Processing files with Qwen Code...')
        print(f'Max iterations: {max_iterations}')
        print()

        try:
            # Run Qwen Code in the vault directory
            # On Windows, use shell=True to find npm-installed commands
            # Use -y flag for YOLO mode (auto-approve tool actions)
            result = subprocess.run(
                ['qwen', '-p', prompt, '-y'],
                cwd=str(self.vault_path),
                capture_output=False,
                text=True,
                timeout=max_iterations * 300,  # 5 minutes per iteration max
                shell=(sys.platform == 'win32')
            )

            if result.returncode == 0:
                print('Processing completed successfully!')
                self._update_dashboard_status('Processing completed', 'success')
                return True
            else:
                print(f'Processing completed with warnings (exit code: {result.returncode})')
                return True

        except subprocess.TimeoutExpired:
            print('Error: Processing timed out')
            self._update_dashboard_status('Processing timed out', 'error')
            return False
        except FileNotFoundError:
            print('Error: Qwen Code not found. Please install it.')
            return False
        except Exception as e:
            print(f'Error during processing: {e}')
            return False
    
    def _build_process_prompt(self) -> str:
        """
        Build the prompt for Claude Code to process files.
        
        Returns:
            str: The prompt to send to Claude Code
        """
        pending_count = len(self.get_pending_files())
        
        prompt = f'''You are an AI Employee assistant. Process the files in the /Needs_Action folder.

**Context:**
- Vault: {self.vault_path}
- Pending files: {pending_count}
- Current time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

**Your Tasks:**

1. **Read** all files in /Needs_Action folder
2. **Understand** what action is needed for each file
3. **Process** each file according to its type and content:
   - For file drops: Review and categorize
   - For emails: Draft responses if needed
   - For messages: Determine appropriate action
4. **Update** Dashboard.md with current status
5. **Move** completed files to /Done folder
6. **Create** Plan.md files for complex multi-step tasks

**Rules:**
- Be thorough but efficient
- Flag anything over $500 for approval
- Always be professional in drafted communications
- If unsure, create an approval request in /Pending_Approval
- Update the Dashboard after each action

**Completion:**
When all files are processed and moved to /Done, output:
<promise>TASK_COMPLETE</promise>

Start by reading the files in /Needs_Action and listing what you found.'''
        
        return prompt
    
    def generate_briefing(self) -> bool:
        """
        Generate a CEO briefing using Claude Code.
        
        Returns:
            bool: True if briefing was generated successfully
        """
        print('Generating CEO Briefing...')
        
        prompt = f'''You are an AI Employee assistant. Generate a weekly CEO briefing.

**Context:**
- Vault: {self.vault_path}
- Current time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

**Your Tasks:**

1. **Read** the Company_Handbook.md for business goals and rules
2. **Review** files in /Done folder from the past week
3. **Check** Dashboard.md for current status
4. **Generate** a briefing file in /Briefings folder with:
   - Executive Summary
   - Completed Tasks this week
   - Revenue/Financial summary (if available)
   - Bottlenecks identified
   - Proactive suggestions
   - Upcoming deadlines

**Output:**
Create a file: /Briefings/{datetime.now().strftime('%Y-%m-%d')}_CEO_Briefing.md

Use this template:
```markdown
---
generated: {datetime.now().isoformat()}
period: Weekly Briefing
---

# CEO Briefing

## Executive Summary
[Brief overview of the week]

## Completed Tasks
[List key completed tasks]

## Financial Summary
[Revenue, expenses, notable transactions]

## Bottlenecks
[Any delays or issues identified]

## Proactive Suggestions
[AI recommendations for improvement]

## Upcoming Deadlines
[Important dates to remember]
```

Start by reading the relevant files and then create the briefing.'''
        
        if not self._check_qwen_code():
            print('Warning: Qwen Code not found.')
            print('Please run manually with the prompt below:')
            print()
            print(prompt)
            return False

        try:
            # On Windows, use shell=True to find npm-installed commands
            # Use -y flag for YOLO mode (auto-approve tool actions)
            result = subprocess.run(
                ['qwen', '-p', prompt, '-y'],
                cwd=str(self.vault_path),
                capture_output=False,
                text=True,
                timeout=600,
                shell=(sys.platform == 'win32')
            )
            
            if result.returncode == 0:
                print('Briefing generated successfully!')
                return True
            else:
                print(f'Briefing completed with warnings')
                return True
                
        except Exception as e:
            print(f'Error generating briefing: {e}')
            return False
    
    def _check_qwen_code(self) -> bool:
        """
        Check if Qwen Code is installed and available.

        Returns:
            bool: True if Qwen Code is available
        """
        try:
            # On Windows, use shell=True to find npm-installed commands
            result = subprocess.run(
                ['qwen', '--version'],
                capture_output=True,
                text=True,
                timeout=10,
                shell=(sys.platform == 'win32')
            )
            return result.returncode == 0
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return False
    
    def _update_dashboard_status(self, message: str, status: str = 'info'):
        """
        Update the Dashboard.md with latest status.
        
        Args:
            message: Status message to add
            status: Status type (info, success, error)
        """
        if not self.dashboard.exists():
            return
        
        try:
            content = self.dashboard.read_text(encoding='utf-8')
            
            # Update timestamp
            content = re.sub(
                r'last_updated: .*',
                f'last_updated: {datetime.now().isoformat()}',
                content
            )
            
            # Add activity note
            status_emoji = {'success': '✅', 'error': '❌', 'info': 'ℹ️'}.get(status, 'ℹ️')
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Find and update the activity line
            if '*Last AI Employee Activity:' in content:
                content = re.sub(
                    r'\*Last AI Employee Activity:.*',
                    f'*Last AI Employee Activity: {timestamp} - {status_emoji} {message}*',
                    content
                )
            else:
                # Add activity line at the end
                content += f'\n\n*Last AI Employee Activity: {timestamp} - {status_emoji} {message}*\n'
            
            self.dashboard.write_text(content, encoding='utf-8')
            
        except Exception as e:
            print(f'Warning: Could not update dashboard: {e}')
    
    def run_daemon(self, check_interval: int = 30):
        """
        Run the orchestrator in daemon mode, processing files as they appear.
        
        Args:
            check_interval: Seconds between checks
        """
        import time
        
        print(f'Starting Orchestrator Daemon')
        print(f'Checking for new files every {check_interval}s')
        print(f'Press Ctrl+C to stop')
        print()
        
        last_check = set()
        
        try:
            while True:
                current_files = set(f.name for f in self.get_pending_files())
                
                # Check for new files
                new_files = current_files - last_check
                
                if new_files:
                    print(f'[{datetime.now().strftime("%H:%M:%S")}] Detected {len(new_files)} new file(s)')
                    self.process_files()
                
                last_check = current_files
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            print('\nOrchestrator Daemon stopped')


def main():
    parser = argparse.ArgumentParser(
        description='AI Employee Orchestrator',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python orchestrator.py                          # Auto-detect vault
  python orchestrator.py /path/to/vault --process # Process pending files
  python orchestrator.py --briefing               # Generate CEO briefing
  python orchestrator.py --daemon                 # Run continuously
        '''
    )
    
    parser.add_argument(
        'vault_path',
        nargs='?',
        default=None,
        help='Path to Obsidian vault (default: auto-detect)'
    )
    parser.add_argument(
        '--process',
        action='store_true',
        help='Process all files in Needs_Action'
    )
    parser.add_argument(
        '--briefing',
        action='store_true',
        help='Generate CEO briefing'
    )
    parser.add_argument(
        '--daemon',
        action='store_true',
        help='Run in daemon mode (continuous processing)'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=30,
        help='Daemon check interval in seconds (default: 30)'
    )
    
    args = parser.parse_args()
    
    # Auto-detect vault path if not provided
    vault_path = args.vault_path
    if not vault_path:
        # Try relative path first
        relative_vault = Path(__file__).parent / 'AI_Employee_Vault'
        if relative_vault.exists():
            vault_path = str(relative_vault)
        else:
            print('Error: Could not auto-detect vault path.')
            print('Please provide the path as an argument.')
            sys.exit(1)
    
    # Validate vault path
    if not Path(vault_path).exists():
        print(f'Error: Vault path does not exist: {vault_path}')
        sys.exit(1)
    
    # Create orchestrator
    orchestrator = Orchestrator(vault_path)
    
    # Execute requested action
    if args.briefing:
        success = orchestrator.generate_briefing()
    elif args.daemon:
        orchestrator.run_daemon(args.interval)
        success = True
    elif args.process or True:  # Default to process if no action specified
        success = orchestrator.process_files()
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
