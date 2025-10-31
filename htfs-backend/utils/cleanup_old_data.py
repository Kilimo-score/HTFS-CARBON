"""
Data Cleanup Utility

PURPOSE:
Removes old or outdated CSV training data files before generating new datasets.
This prevents confusion from having multiple versions of training data and
ensures you're always working with the latest generated data.

WHAT THIS DOES:
1. Scans the data/ directory for old CSV files
2. Deletes training, validation, and test datasets (both regular and enhanced)
3. Reports what was deleted and file sizes
4. Prepares a clean slate for new data generation

WHEN TO USE:
- Before running generate_realistic_data.py
- When you want to start fresh with new training data
- After changing data generation parameters
- When debugging data-related issues

FILES REMOVED:
- training_data.csv (old format)
- validation_data.csv (old format)
- test_data.csv (old format)
- training_data_enhanced.csv (enhanced format)
- validation_data_enhanced.csv (enhanced format)
- test_data_enhanced.csv (enhanced format)

USAGE:
python utils/cleanup_old_data.py

SAFETY:
- Only deletes specific CSV files in data/ directory
- Does not delete models, calibration data, or other files
- Reports what was deleted so you can verify
"""

import os
from pathlib import Path


def cleanup_old_data():
    """
    Remove old CSV files that will be replaced by new data generation.
    
    Deletes training, validation, and test datasets to ensure a clean
    state before generating new data. Reports deletion status for each file.
    """
    data_dir = Path("data")
    
    # List of CSV files to delete (old training datasets)
    files_to_delete = [
        "training_data.csv",
        "validation_data.csv", 
        "test_data.csv",
        "training_data_enhanced.csv",
        "validation_data_enhanced.csv",
        "test_data_enhanced.csv"
    ]
    
    print("=" * 60)
    print("Cleaning up old data files")
    print("=" * 60)
    
    deleted_count = 0
    total_size = 0
    
    # ========================================
    # Delete each file if it exists
    # ========================================
    for filename in files_to_delete:
        file_path = data_dir / filename
        
        if file_path.exists():
            # Get file size before deletion
            file_size = file_path.stat().st_size
            
            # Delete the file
            os.remove(file_path)
            
            # Update counters
            deleted_count += 1
            total_size += file_size
            
            # Report deletion
            size_kb = file_size / 1024
            if size_kb < 1024:
                size_str = f"{size_kb:.1f} KB"
            else:
                size_str = f"{size_kb/1024:.1f} MB"
            
            print(f"  Deleted: {filename} ({size_str})")
        else:
            print(f"  Not found: {filename} (skipped)")
    
    # ========================================
    # Print summary
    # ========================================
    print("\n" + "=" * 60)
    print(f"Cleanup complete: Deleted {deleted_count} file(s)")
    
    if total_size > 0:
        total_mb = total_size / (1024 * 1024)
        print(f"Total space freed: {total_mb:.2f} MB")
    
    print("=" * 60)
    print("Next step: Run 'python utils/generate_realistic_data.py'")


if __name__ == "__main__":
    cleanup_old_data()