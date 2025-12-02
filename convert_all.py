#!/usr/bin/env python3
"""
Batch converter: Convert all markdown JSON files to TipTap JSON
"""

import os
import glob
import subprocess
from pathlib import Path

def main():
    print("🔄 Batch MD → TipTap Converter")
    print("=" * 50)
    
    # Find all MD files
    md_files = sorted(glob.glob("output/md/batch_*.json"))
    
    if not md_files:
        print("\n❌ No markdown JSON files found in output/md/")
        print("💡 Run digitizer first to generate MD files")
        return
    
    print(f"\n📦 Found {len(md_files)} markdown files")
    
    # Check existing TipTap files
    tiptap_files = glob.glob("output/tiptap/batch_*.json")
    if tiptap_files:
        print(f"📝 {len(tiptap_files)} TipTap files already exist")
        overwrite = input("\n⚠️  Overwrite existing files? (y/n): ").lower()
        if overwrite != 'y':
            print("❌ Cancelled")
            return
    
    print(f"\n🚀 Converting {len(md_files)} files...")
    print()
    
    success_count = 0
    failed_files = []
    
    for i, md_file in enumerate(md_files, 1):
        filename = os.path.basename(md_file)
        print(f"[{i}/{len(md_files)}] {filename}...", end=" ")
        
        try:
            result = subprocess.run(
                ["node", "convert_to_tiptap.js", md_file],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                print("✅")
                success_count += 1
            else:
                print("❌")
                failed_files.append(filename)
                if result.stderr:
                    print(f"    Error: {result.stderr[:100]}")
        
        except subprocess.TimeoutExpired:
            print("⏱️  Timeout")
            failed_files.append(filename)
        except Exception as e:
            print(f"❌ {str(e)[:50]}")
            failed_files.append(filename)
    
    # Summary
    print()
    print("=" * 50)
    print(f"✅ Successfully converted: {success_count}/{len(md_files)}")
    
    if failed_files:
        print(f"❌ Failed: {len(failed_files)}")
        print("\nFailed files:")
        for f in failed_files:
            print(f"  - {f}")
    else:
        print("🎉 All files converted successfully!")
    
    print()
    print(f"📁 Output directory: output/tiptap/")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
