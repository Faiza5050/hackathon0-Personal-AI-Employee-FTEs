"""
     File Mover Script
     Moves files from Needs_Action to Done folder with logging.
     """

import shutil
from pathlib import Path
from datetime import datetime
    
    
def move_files():
         # Define paths
         needs_action = Path("Needs_Action")
         done = Path("Done")
         log_file = done / "file_move_log.txt"
    
         # Files to move
         files_to_move = [
             "test_file.txt",
             "FILE_20260327_180104_test_file.txt.md"
         ]
    
         # Ensure folders exist
         needs_action.mkdir(parents=True, exist_ok=True)
         done.mkdir(parents=True, exist_ok=True)
             # Track results
         moved = []
         missing = []
         errors = []
    
         # Process each file
         for filename in files_to_move:
             src = needs_action / filename
             dst = done / filename
    
             if src.exists():
                 try:
                     shutil.move(str(src), str(dst))
                     moved.append(filename)
                     print(f"✓ Moved: {filename}")
                 except PermissionError as e:
                     errors.append((filename, f"Permission denied: {e}"))
                     print(f"✗ Error moving {filename}: Permission denied")
                 except Exception as e:
                     errors.append((filename, str(e)))
                     print(f"✗ Error moving {filename}: {e}")
             else:
                 missing.append(filename)
                 print(f"⚠ Missing: {filename}")
    
         # Write log file
         timestamp = datetime.now().isoformat()
         with open(log_file, "w", encoding="utf-8") as f:
             f.write(f"File Move Log - {timestamp}\n")
             f.write("=" * 50 + "\n\n")
    
             f.write("MOVED FILES:\n")
             for filename in moved:
                 f.write(f"  - {filename} | Status: Moved | Time: {timestamp}\n")
    
             f.write("\nMISSING FILES:\n")
             for filename in missing:
                 f.write(f"  - {filename} | Status: Missing | Time: {timestamp}\n")
    
             f.write("\nERRORS:\n")
             for filename, error in errors:
                 f.write(f"  - {filename} | Status: Error | {error}\n")
    
         # Summary
         print("\n" + "=" * 50)
         print(f"Summary: {len(moved)} moved, {len(missing)} missing, {len(errors)} errors")
         print(f"Log saved to: {log_file}")
    
    
if __name__ == "__main__":
     move_files()
