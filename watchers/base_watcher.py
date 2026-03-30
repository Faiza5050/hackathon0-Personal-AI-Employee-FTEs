"""
Base Watcher Module

Abstract base class for all watcher scripts in the AI Employee system.
All watchers inherit from this class and implement check_for_updates() and create_action_file().
"""

import time
import logging
from pathlib import Path
from abc import ABC, abstractmethod
from datetime import datetime


class BaseWatcher(ABC):
    """
    Base class for all AI Employee watchers.
    
    Watchers monitor external inputs (Gmail, WhatsApp, filesystem, etc.)
    and create actionable .md files in the Needs_Action folder.
    """
    
    def __init__(self, vault_path: str, check_interval: int = 60):
        """
        Initialize the watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root
            check_interval: Seconds between checks (default: 60)
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.inbox = self.vault_path / 'Inbox'
        self.check_interval = check_interval
        
        # Ensure directories exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.inbox.mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        self._setup_logging()
        
        # Track processed items to avoid duplicates
        self.processed_ids = set()
    
    def _setup_logging(self):
        """Configure logging for the watcher."""
        log_dir = self.vault_path / 'Logs'
        log_dir.mkdir(parents=True, exist_ok=True)
        
        log_file = log_dir / f'{self.__class__.__name__}.log'
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(self.__class__.__name__)
    
    @abstractmethod
    def check_for_updates(self) -> list:
        """
        Check for new items to process.
        
        Returns:
            list: List of new items (each item should have an 'id' field)
        """
        pass
    
    @abstractmethod
    def create_action_file(self, item) -> Path:
        """
        Create a .md action file in the Needs_Action folder.
        
        Args:
            item: The item to create an action file for
            
        Returns:
            Path: Path to the created action file
        """
        pass
    
    def run(self):
        """
        Main run loop for the watcher.
        Continuously checks for updates and creates action files.
        """
        self.logger.info(f'Starting {self.__class__.__name__}')
        self.logger.info(f'Vault path: {self.vault_path}')
        self.logger.info(f'Check interval: {self.check_interval}s')
        
        try:
            while True:
                try:
                    items = self.check_for_updates()
                    for item in items:
                        # Skip if already processed
                        item_id = item.get('id', str(hash(str(item))))
                        if item_id in self.processed_ids:
                            continue
                        
                        self.logger.info(f'Processing new item: {item_id}')
                        action_file = self.create_action_file(item)
                        self.processed_ids.add(item_id)
                        self.logger.info(f'Created action file: {action_file}')
                        
                except Exception as e:
                    self.logger.error(f'Error processing items: {e}')
                
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            self.logger.info(f'{self.__class__.__name__} stopped by user')
        except Exception as e:
            self.logger.error(f'Fatal error: {e}')
            raise
    
    def run_once(self) -> int:
        """
        Run a single check cycle (useful for testing).
        
        Returns:
            int: Number of items processed
        """
        items = self.check_for_updates()
        count = 0
        for item in items:
            item_id = item.get('id', str(hash(str(item))))
            if item_id in self.processed_ids:
                continue
            self.create_action_file(item)
            self.processed_ids.add(item_id)
            count += 1
        return count
