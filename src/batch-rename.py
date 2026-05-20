#!/usr/bin/env python3
"""Batch File Renamer - Rename files with patterns.
Usage: python batch-rename.py <directory> [--prefix PREFIX] [--suffix SUFFIX] [--replace OLD NEW] [--extension EXT] [--dry-run]
"""
import os, sys, argparse
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description="Batch rename files with patterns")
    parser.add_argument("directory", help="Target directory")
    parser.add_argument("--prefix", help="Add prefix to filenames", default="")
    parser.add_argument("--suffix", help="Add suffix to filenames (before extension)", default="")
    parser.add_argument("--replace", nargs=2, metavar=("OLD", "NEW"), help="Replace text in filenames")
    parser.add_argument("--extension", help="Filter by extension (e.g. .txt)")
    parser.add_argument("--dry-run", action="store_true", help="Show what would change without renaming")
    parser.add_argument("--lower", action="store_true", help="Convert filenames to lowercase")
    parser.add_argument("--number", action="store_true", help="Add numbered prefix (001, 002...)")
    
    args = parser.parse_args()
    target = Path(args.directory)
    
    if not target.exists():
        print(f"Directory not found: {args.directory}")
        sys.exit(1)
    
    files = [f for f in target.iterdir() if f.is_file()]
    if args.extension:
        files = [f for f in files if f.suffix.lower() == args.extension.lower()]
    
    if not files:
        print("No files found matching criteria.")
        return
    
    print(f"Found {len(files)} file(s) to rename\n")
    
    renamed = 0
    for i, f in enumerate(sorted(files)):
        stem = f.stem
        ext = f.suffix
        
        if args.lower:
            stem = stem.lower()
            ext = ext.lower()
        
        if args.replace:
            stem = stem.replace(args.replace[0], args.replace[1])
        
        if args.prefix:
            stem = args.prefix + stem
        
        if args.suffix:
            stem = stem + args.suffix
        
        if args.number:
            stem = f"{i+1:03d}_{stem}"
        
        new_name = f.parent / (stem + ext)
        
        if new_name == f:
            print(f"  = {f.name} (unchanged)")
            continue
        
        if args.dry_run:
            print(f"  ~ {f.name} -> {new_name.name}")
        else:
            f.rename(new_name)
            print(f"  + {f.name} -> {new_name.name}")
        renamed += 1
    
    print(f"\n{'Dry run: ' if args.dry_run else ''}{renamed} file(s) processed.")

if __name__ == "__main__":
    main()
