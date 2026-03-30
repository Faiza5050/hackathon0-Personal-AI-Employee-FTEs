"""
File System Watcher

Monitors the Inbox folder for new files and creates action files in Needs_Action.
This is the Bronze tier watcher - simple, reliable, and doesn't require API credentials.

Usage:
    python filesystem_watcher.py /path/to/AI_Employee_Vault
"""

import sys
import shutil
import time
from pathlib import Path
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent

from base_watcher import BaseWatcher


class DropFolderHandler(FileSystemEventHandler):
    """Handles file system events in the Inbox folder."""
    
    def __init__(self, vault_path: Path, processed_callback=None):
        """
        Initialize the handler.
        
        Args:
            vault_path: Path to the vault root
            processed_callback: Optional callback function(item) called after processing
        """
        self.vault_path = vault_path
        self.needs_action = vault_path / 'Needs_Action'
        self.processed_callback = processed_callback
        self.processed_files = set()
    
    def on_created(self, event):
        """Handle file creation events."""
        if isinstance(event, FileCreatedEvent) and not event.is_directory:
            source = Path(event.src_path)
            
            # Skip hidden files and already processed files
            if source.name.startswith('.') or source.name in self.processed_files:
                return
            
            # Skip if file is still being written (check if file exists and size is stable)
            try:
                if not source.exists():
                    return
                # Quick check - if file size changed in last second, wait
                initial_size = source.stat().st_size
                import time
                time.sleep(0.5)
                if source.stat().st_size != initial_size:
                    return  # File still being written
            except (OSError, FileNotFoundError):
                return
            
            self.process_file(source)
    
    def process_file(self, source: Path) -> Path:
        """
        Process a new file dropped in the Inbox.
        
        Args:
            source: Path to the source file
            
        Returns:
            Path: Path to the created action file
        """
        # Generate unique filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        action_filename = f'FILE_{timestamp}_{source.name}.md'
        dest = self.needs_action / action_filename
        
        # Copy file to Needs_Action
        shutil.copy2(source, self.needs_action / source.name)
        
        # Create metadata action file
        metadata = self.create_metadata(source, timestamp)
        dest.write_text(metadata, encoding='utf-8')
        
        self.processed_files.add(source.name)
        
        if self.processed_callback:
            self.processed_callback({
                'id': source.name,
                'type': 'file_drop',
                'action_file': dest
            })
        
        return dest
    
    def create_metadata(self, source: Path, timestamp: str) -> str:
        """
        Create markdown metadata for the dropped file.
        
        Args:
            source: Path to the source file
            timestamp: Timestamp string
            
        Returns:
            str: Markdown content for the action file
        """
        try:
            file_size = source.stat().st_size
        except OSError:
            file_size = 0
        
        # Determine file type
        file_type = source.suffix.lower().replace('.', '')
        if not file_type:
            file_type = 'unknown'
        
        content = f'''---
type: file_drop
original_name: {source.name}
file_type: {file_type}
size: {file_size}
received: {datetime.now().isoformat()}
priority: normal
status: pending
---

# File Drop for Processing

**Original File:** `{source.name}`

**File Type:** {file_type}

**Size:** {self._format_size(file_size)}

**Received:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## Content Preview

*Add content preview or notes here*

---

## Suggested Actions

- [ ] Review file content
- [ ] Categorize file type
- [ ] Take necessary action
- [ ] Move to /Done when complete

---

## Processing Notes

*Add notes about how this file was processed*
'''
        return content
    
    def _format_size(self, size: int) -> str:
        """Format file size in human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024:
                return f'{size:.1f} {unit}'
            size /= 1024
        return f'{size:.1f} TB'


class FilesystemWatcher(BaseWatcher):
    """
    Watcher that monitors the Inbox folder for new files.
    Uses watchdog for efficient file system event monitoring.
    """
    
    def __init__(self, vault_path: str, check_interval: int = 5):
        """
        Initialize the filesystem watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root
            check_interval: Check interval (not used with watchdog, but kept for API compatibility)
        """
        super().__init__(vault_path, check_interval)
        self.observer = None
        self.handler = None
    
    def check_for_updates(self) -> list:
        """
        Check for new files in the Inbox folder.
        
        This method scans the Inbox for files not yet processed.
        Note: When using run() with watchdog, this method is not called.
        It's provided for compatibility and run_once() testing.
        
        Returns:
            list: List of new file items
        """
        items = []
        
        if not self.inbox.exists():
            return items
        
        for file_path in self.inbox.iterdir():
            if file_path.is_file() and not file_path.name.startswith('.'):
                if file_path.name not in self.processed_ids:
                    items.append({
                        'id': file_path.name,
                        'path': file_path,
                        'type': 'file_drop'
                    })
        
        return items
    
    def create_action_file(self, item) -> Path:
        """
        Create an action file for a dropped file.
        
        Args:
            item: File item dict with 'path' key
            
        Returns:
            Path: Path to the created action file
        """
        source = item['path']
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Copy file to Needs_Action
        shutil.copy2(source, self.needs_action / source.name)
        
        # Create metadata
        handler = DropFolderHandler(self.vault_path)
        metadata = handler.create_metadata(source, timestamp)
        
        # Write action file
        action_filename = f'FILE_{timestamp}_{source.name}.md'
        dest = self.needs_action / action_filename
        dest.write_text(metadata, encoding='utf-8')
        
        return dest
    
    def run(self):
        """
        Run the filesystem watcher using watchdog.
        Provides real-time file monitoring.
        """
        self.logger.info(f'Starting {self.__class__.__name__}')
        self.logger.info(f'Watching: {self.inbox}')
        
        self.handler = DropFolderHandler(self.vault_path, self._on_item_processed)
        self.observer = Observer()
        self.observer.schedule(self.handler, str(self.inbox), recursive=False)
        self.observer.start()
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self.logger.info(f'{self.__class__.__name__} stopped by user')
            self.observer.stop()
        except Exception as e:
            self.logger.error(f'Fatal error: {e}')
            self.observer.stop()
            raise
        
        self.observer.join()
    
    def _on_item_processed(self, item):
        """Callback when an item is processed."""
        self.processed_ids.add(item['id'])
        self.logger.info(f'Processed: {item["id"]}')
    
    def stop(self):
        """Stop the watcher."""
        if self.observer:
            self.observer.stop()
            self.observer.join()


if __name__ == '__main__':
    # Default vault path
    default_vault = str(Path(__file__).parent.parent / 'AI_Employee_Vault')
    
    # Get vault path from command line or use default
    vault_path = sys.argv[1] if len(sys.argv) > 1 else default_vault
    
    # Validate vault path
    if not Path(vault_path).exists():
        print(f'Error: Vault path does not exist: {vault_path}')
        sys.exit(1)
    
    # Create and run watcher
    watcher = FilesystemWatcher(vault_path)
    
    print(f'Filesystem Watcher starting...')
    print(f'Watching: {vault_path}\\Inbox')
    print(f'Press Ctrl+C to stop')
    print()
    
    watcher.run()
