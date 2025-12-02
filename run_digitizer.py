#!/usr/bin/env python3
"""
Interactive PDF Question Digitizer
User-friendly wrapper for digitizer.py with dynamic options
"""

import os
import sys
import glob
from pathlib import Path

def print_banner():
    print("=" * 60)
    print("  📄 PDF Question Digitizer - Interactive Mode")
    print("=" * 60)
    print()

def get_pdf_files():
    """Find all PDF files in current directory"""
    pdf_files = glob.glob("*.pdf")
    return pdf_files

def select_pdf():
    """Interactive PDF selection"""
    pdfs = get_pdf_files()
    
    if not pdfs:
        print("❌ No PDF files found in current directory!")
        print("📁 Please add a PDF file and try again.")
        sys.exit(1)
    
    if len(pdfs) == 1:
        print(f"📄 Found PDF: {pdfs[0]}")
        choice = input("Use this file? (y/n): ").lower()
        if choice == 'y':
            return pdfs[0]
    
    print("\n📚 Available PDF files:")
    for i, pdf in enumerate(pdfs, 1):
        size_mb = os.path.getsize(pdf) / (1024 * 1024)
        print(f"  {i}. {pdf} ({size_mb:.2f} MB)")
    
    while True:
        try:
            choice = input(f"\nSelect PDF (1-{len(pdfs)}): ")
            idx = int(choice) - 1
            if 0 <= idx < len(pdfs):
                return pdfs[idx]
            print(f"Please enter a number between 1 and {len(pdfs)}")
        except ValueError:
            print("Please enter a valid number")

def get_question_config():
    """Get question configuration interactively"""
    print("\n⚙️  Question Configuration")
    print("-" * 40)
    
    # Total questions
    while True:
        try:
            total = input("Total number of questions (default: 180): ").strip()
            total = int(total) if total else 180
            if total > 0:
                break
            print("Please enter a positive number")
        except ValueError:
            print("Please enter a valid number")
    
    # Batch size
    while True:
        try:
            batch = input("Questions per batch (default: 3): ").strip()
            batch = int(batch) if batch else 3
            if 0 < batch <= total:
                break
            print(f"Batch size must be between 1 and {total}")
        except ValueError:
            print("Please enter a valid number")
    
    # Starting question
    existing_batches = glob.glob("output/md/batch_*.json")
    if existing_batches:
        print(f"\n📦 Found {len(existing_batches)} existing batch files")
        resume = input("Resume from last batch? (y/n): ").lower()
        if resume == 'y':
            # Extract highest question number
            last_batch = sorted(existing_batches)[-1]
            # Parse filename like "batch_1_3.json"
            import re
            match = re.search(r'batch_\d+_(\d+)\.json', last_batch)
            if match:
                start = int(match.group(1)) + 1
                print(f"✅ Resuming from question {start}")
            else:
                start = 1
        else:
            start = 1
    else:
        start = 1
    
    return total, batch, start

def check_existing_uri():
    """Check if there's a saved file URI"""
    uri_file = ".last_file_uri"
    if os.path.exists(uri_file):
        with open(uri_file, 'r') as f:
            uri = f.read().strip()
        print(f"\n💾 Found saved file URI from previous session")
        reuse = input("Reuse existing upload? (y/n): ").lower()
        if reuse == 'y':
            return uri
    return None

def save_file_uri(uri):
    """Save file URI for future use"""
    with open(".last_file_uri", 'w') as f:
        f.write(uri)

def run_digitizer(pdf_file, total, batch, start, file_uri=None):
    """Run the digitizer with specified parameters"""
    
    # Update digitizer.py with new parameters
    print("\n🚀 Starting digitizer...")
    print(f"   PDF: {pdf_file}")
    print(f"   Questions: {start} to {total}")
    print(f"   Batch size: {batch}")
    print()
    
    # Build command
    cmd_parts = [
        "python", "digitizer.py",
        pdf_file,
        str(total),
        str(batch),
        str(start)
    ]
    
    if file_uri:
        cmd_parts.append(file_uri)
    
    cmd = " ".join(cmd_parts)
    print(f"💻 Command: {cmd}\n")
    
    # Execute
    result = os.system(cmd)
    
    return result == 0

def convert_to_tiptap():
    """Convert all MD files to TipTap JSON"""
    md_files = glob.glob("output/md/batch_*.json")
    
    if not md_files:
        print("\n⚠️  No markdown JSON files found to convert")
        return
    
    print(f"\n🔄 Found {len(md_files)} markdown files")
    convert = input("Convert all to TipTap JSON? (y/n): ").lower()
    
    if convert != 'y':
        return
    
    print("\n📝 Converting to TipTap JSON...")
    for md_file in md_files:
        filename = os.path.basename(md_file)
        print(f"  ✓ Converting {filename}...")
        os.system(f"node convert_to_tiptap.js \"{md_file}\"")
    
    print("\n✅ All conversions complete!")

def main():
    print_banner()
    
    # Select PDF
    pdf_file = select_pdf()
    
    # Get configuration
    total, batch, start = get_question_config()
    
    # Check for existing URI
    file_uri = check_existing_uri()
    
    # Confirm
    print("\n📋 Summary:")
    print(f"  PDF File: {pdf_file}")
    print(f"  Total Questions: {total}")
    print(f"  Batch Size: {batch}")
    print(f"  Starting From: Question {start}")
    print(f"  Estimated Batches: {(total - start + 1 + batch - 1) // batch}")
    
    proceed = input("\n▶️  Proceed with digitization? (y/n): ").lower()
    if proceed != 'y':
        print("❌ Cancelled")
        sys.exit(0)
    
    # Run digitizer
    success = run_digitizer(pdf_file, total, batch, start, file_uri)
    
    if success:
        print("\n✅ Digitization complete!")
        
        # Offer TipTap conversion
        convert_to_tiptap()
        
        print("\n🎉 All done!")
        print(f"📁 Markdown JSON: output/md/")
        print(f"📁 TipTap JSON: output/tiptap/")
    else:
        print("\n❌ Digitization failed. Check the logs above.")
        sys.exit(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
