"""
Bronze Tier Test Script

Verifies the Bronze tier implementation is working correctly.

Usage:
    python test_bronze_tier.py
"""

import sys
import time
from pathlib import Path


def test_vault_structure():
    """Test 1: Verify vault folder structure exists."""
    print('=' * 60)
    print('TEST 1: Vault Folder Structure')
    print('=' * 60)
    
    vault_path = Path(__file__).parent / 'AI_Employee_Vault'
    required_folders = [
        'Inbox',
        'Needs_Action',
        'Done',
        'Pending_Approval',
        'Plans',
        'Briefings',
        'Accounting'
    ]
    
    all_exist = True
    for folder in required_folders:
        folder_path = vault_path / folder
        if folder_path.exists() and folder_path.is_dir():
            print(f'  ✓ {folder}/')
        else:
            print(f'  ✗ {folder}/ - MISSING')
            all_exist = False
    
    if all_exist:
        print('\n✅ TEST 1 PASSED: All vault folders exist\n')
        return True
    else:
        print('\n❌ TEST 1 FAILED: Some folders missing\n')
        return False


def test_core_files():
    """Test 2: Verify core files exist."""
    print('=' * 60)
    print('TEST 2: Core Files')
    print('=' * 60)
    
    vault_path = Path(__file__).parent / 'AI_Employee_Vault'
    required_files = [
        'Dashboard.md',
        'Company_Handbook.md'
    ]
    
    all_exist = True
    for file in required_files:
        file_path = vault_path / file
        if file_path.exists():
            content = file_path.read_text(encoding='utf-8')
            print(f'  ✓ {file} ({len(content)} bytes)')
        else:
            print(f'  ✗ {file} - MISSING')
            all_exist = False
    
    if all_exist:
        print('\n✅ TEST 2 PASSED: All core files exist\n')
        return True
    else:
        print('\n❌ TEST 2 FAILED: Some files missing\n')
        return False


def test_watcher_files():
    """Test 3: Verify watcher files exist."""
    print('=' * 60)
    print('TEST 3: Watcher Files')
    print('=' * 60)
    
    watchers_path = Path(__file__).parent / 'watchers'
    required_files = [
        'base_watcher.py',
        'filesystem_watcher.py',
        'requirements.txt'
    ]
    
    all_exist = True
    for file in required_files:
        file_path = watchers_path / file
        if file_path.exists():
            content = file_path.read_text(encoding='utf-8')
            print(f'  ✓ {file} ({len(content)} bytes)')
        else:
            print(f'  ✗ {file} - MISSING')
            all_exist = False
    
    if all_exist:
        print('\n✅ TEST 3 PASSED: All watcher files exist\n')
        return True
    else:
        print('\n❌ TEST 3 FAILED: Some files missing\n')
        return False


def test_watcher_import():
    """Test 4: Verify watcher can be imported."""
    print('=' * 60)
    print('TEST 4: Watcher Import')
    print('=' * 60)
    
    try:
        sys.path.insert(0, str(Path(__file__).parent / 'watchers'))
        from base_watcher import BaseWatcher
        print('  ✓ base_watcher imported successfully')
        
        from filesystem_watcher import FilesystemWatcher
        print('  ✓ filesystem_watcher imported successfully')
        
        print('\n✅ TEST 4 PASSED: Watcher modules import correctly\n')
        return True
        
    except ImportError as e:
        print(f'  ✗ Import error: {e}')
        print('\n❌ TEST 4 FAILED: Import error\n')
        return False
    except Exception as e:
        print(f'  ✗ Error: {e}')
        print('\n❌ TEST 4 FAILED: Unexpected error\n')
        return False


def test_watcher_instantiation():
    """Test 5: Verify watcher can be instantiated."""
    print('=' * 60)
    print('TEST 5: Watcher Instantiation')
    print('=' * 60)
    
    vault_path = Path(__file__).parent / 'AI_Employee_Vault'
    
    try:
        sys.path.insert(0, str(Path(__file__).parent / 'watchers'))
        from filesystem_watcher import FilesystemWatcher
        
        watcher = FilesystemWatcher(str(vault_path))
        print(f'  ✓ Watcher instantiated')
        print(f'  ✓ Vault path: {watcher.vault_path}')
        print(f'  ✓ Needs_Action: {watcher.needs_action}')
        print(f'  ✓ Inbox: {watcher.inbox}')
        
        print('\n✅ TEST 5 PASSED: Watcher instantiated correctly\n')
        return True
        
    except Exception as e:
        print(f'  ✗ Error: {e}')
        print('\n❌ TEST 5 FAILED: Instantiation error\n')
        return False


def test_file_drop():
    """Test 6: Test file drop detection."""
    print('=' * 60)
    print('TEST 6: File Drop Detection')
    print('=' * 60)
    
    vault_path = Path(__file__).parent / 'AI_Employee_Vault'
    inbox = vault_path / 'Inbox'
    
    try:
        # Create test file
        test_file = inbox / 'test_bronze_tier.txt'
        test_content = 'This is a test file for Bronze Tier verification.'
        test_file.write_text(test_content, encoding='utf-8')
        print(f'  ✓ Created test file: {test_file}')
        
        # Import and run watcher
        sys.path.insert(0, str(Path(__file__).parent / 'watchers'))
        from filesystem_watcher import FilesystemWatcher, DropFolderHandler
        
        # Manually process the file
        handler = DropFolderHandler(vault_path)
        action_file = handler.process_file(test_file)
        
        print(f'  ✓ Action file created: {action_file.name}')
        
        # Verify action file exists
        if action_file.exists():
            print(f'  ✓ Action file exists in Needs_Action/')
            content = action_file.read_text(encoding='utf-8')
            if 'type: file_drop' in content:
                print(f'  ✓ Action file has correct metadata')
            
            print('\n✅ TEST 6 PASSED: File drop detection working\n')
            return True
        else:
            print(f'  ✗ Action file not found')
            print('\n❌ TEST 6 FAILED: Action file not created\n')
            return False
            
    except Exception as e:
        print(f'  ✗ Error: {e}')
        import traceback
        traceback.print_exc()
        print('\n❌ TEST 6 FAILED: Error during test\n')
        return False


def test_orchestrator():
    """Test 7: Test orchestrator availability."""
    print('=' * 60)
    print('TEST 7: Orchestrator')
    print('=' * 60)
    
    orchestrator_path = Path(__file__).parent / 'orchestrator.py'
    
    if orchestrator_path.exists():
        content = orchestrator_path.read_text(encoding='utf-8')
        print(f'  ✓ orchestrator.py exists ({len(content)} bytes)')
        
        # Try to import
        try:
            from orchestrator import Orchestrator
            vault_path = Path(__file__).parent / 'AI_Employee_Vault'
            orch = Orchestrator(str(vault_path))
            print(f'  ✓ Orchestrator can be instantiated')
            
            # Check for Claude Code
            if orch._check_claude_code():
                print(f'  ✓ Claude Code is available')
            else:
                print(f'  ⚠ Claude Code not found (install to enable processing)')
            
            print('\n✅ TEST 7 PASSED: Orchestrator ready\n')
            return True
            
        except Exception as e:
            print(f'  ✗ Error: {e}')
            print('\n❌ TEST 7 FAILED: Orchestrator error\n')
            return False
    else:
        print(f'  ✗ orchestrator.py - MISSING')
        print('\n❌ TEST 7 FAILED: Orchestrator missing\n')
        return False


def run_all_tests():
    """Run all Bronze Tier tests."""
    print('\n')
    print('╔' + '=' * 58 + '╗')
    print('║' + ' ' * 10 + 'BRONZE TIER VERIFICATION' + ' ' * 22 + '║')
    print('╚' + '=' * 58 + '╝')
    print()
    
    tests = [
        ('Vault Structure', test_vault_structure),
        ('Core Files', test_core_files),
        ('Watcher Files', test_watcher_files),
        ('Watcher Import', test_watcher_import),
        ('Watcher Instantiation', test_watcher_instantiation),
        ('File Drop Detection', test_file_drop),
        ('Orchestrator', test_orchestrator)
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f'Unexpected error in {name}: {e}')
            results.append((name, False))
        time.sleep(0.5)
    
    # Summary
    print('=' * 60)
    print('TEST SUMMARY')
    print('=' * 60)
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    for name, result in results:
        status = '✅ PASS' if result else '❌ FAIL'
        print(f'  {status}: {name}')
    
    print()
    print(f'Results: {passed}/{total} tests passed')
    
    if passed == total:
        print()
        print('🎉 ALL TESTS PASSED! Bronze Tier is complete!')
        print()
        print('Next steps:')
        print('  1. Install dependencies: pip install -r watchers/requirements.txt')
        print('  2. Start watcher: python watchers/filesystem_watcher.py')
        print('  3. Drop a file in AI_Employee_Vault/Inbox/')
        print('  4. Run: python orchestrator.py --process')
        return True
    else:
        print()
        print('⚠️  Some tests failed. Please review the errors above.')
        return False


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
