#!/usr/bin/env python3
"""Duplicate File Finder - Find and optionally remove duplicate files.
Usage: python find-dupes.py <directory> [--min-size SIZE] [--delete] [--move-to DIR]
"""
import os, sys, hashlib, argparse
from pathlib import Path
from collections import defaultdict

def hash_file(path, blocksize=65536):
    hasher = hashlib.md5()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(blocksize), b""):
            hasher.update(block)
    return hasher.hexdigest()

def format_size(size):
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"

def main():
    parser = argparse.ArgumentParser(description="Find duplicate files")
    parser.add_argument("directory", help="Directory to scan")
    parser.add_argument("--min-size", type=int, default=1, help="Minimum file size in bytes")
    parser.add_argument("--delete", action="store_true", help="Delete duplicates (keeps one copy)")
    parser.add_argument("--move-to", help="Move duplicates to a directory instead of deleting")
    parser.add_argument("--yes", "-y", action="store_true", help="Skip confirmation")
    
    args = parser.parse_args()
    target = Path(args.directory)
    
    if not target.exists():
        print(f"Directory not found: {args.directory}")
        return
    
    print(f"Scanning {target}...")
    
    # First pass: group by size
    size_groups = defaultdict(list)
    for f in target.rglob("*"):
        if f.is_file() and f.stat().st_size >= args.min_size:
            size_groups[f.stat().st_size].append(f)
    
    print(f"Total files: {sum(len(v) for v in size_groups.values())}")
    
    # Second pass: hash files with matching sizes
    hash_groups = defaultdict(list)
    for size, files in size_groups.items():
        if len(files) < 2:
            continue
        for f in files:
            h = hash_file(f)
            hash_groups[h].append(f)
    
    duplicates = {h: files for h, files in hash_groups.items() if len(files) > 1}
    
    if not duplicates:
        print("\nNo duplicate files found.")
        return
    
    wasted = 0
    print(f"\n{'='*60}")
    print(f"Found {len(duplicates)} sets of duplicates:")
    print(f"{'='*60}")
    
    for h, files in sorted(duplicates.items(), key=lambda x: -x[1][0].stat().st_size):
        size = files[0].stat().st_size
        wasted += size * (len(files) - 1)
        print(f"\n  {format_size(size)} - {len(files)} copies")
        for i, f in enumerate(files):
            marker = " [KEPT]" if i == 0 and (args.delete or args.move_to) else ""
            print(f"    {'*' if i == 0 else 'o'} {f}{marker}")
    
    print(f"\n{'='*60}")
    print(f"Wasted space: {format_size(wasted)}")
    print(f"{'='*60}")
    
    if args.move_to:
        move_dir = Path(args.move_to)
        move_dir.mkdir(parents=True, exist_ok=True)
        if not args.yes:
            c = input(f"\nMove {sum(len(v)-1 for v in duplicates.values())} duplicates to {move_dir}? (y/N): ")
            if c.lower() != "y":
                print("Cancelled.")
                return
        moved = 0
        for h, files in duplicates.items():
            for f in files[1:]:
                dest = move_dir / f.name
                if dest.exists():
                    dest = move_dir / f"{f.stem}_{moved}{f.suffix}"
                f.rename(dest)
                moved += 1
                print(f"  moved: {f.name}")
        print(f"\nMoved {moved} duplicates to {move_dir}")
    
    if args.delete:
        if not args.yes and not args.move_to:
            c = input(f"\nDelete {sum(len(v)-1 for v in duplicates.values())} duplicate files? (y/N): ")
            if c.lower() != "y":
                print("Cancelled.")
                return
        deleted = 0
        for h, files in duplicates.items():
            for f in files[1:]:
                f.unlink()
                deleted += 1
        print(f"\nDeleted {deleted} files, freed {format_size(wasted)}")

if __name__ == "__main__":
    main()
