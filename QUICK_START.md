# 🚀 Easy PDF Digitizer - Quick Start

## Interactive Mode (Recommended)

**Easiest way to use:**

```cmd
python run_digitizer.py
```

This will:
- 📄 Auto-detect PDF files
- ⚙️  Ask for configuration (questions, batch size)
- 🔄 Resume from last batch automatically  
- 💾 Remember uploaded file for reuse
- 📝 Offer to convert MD → TipTap
- ✅ Guide you through everything!

## Quick Commands

### Generate Markdown JSON

**Interactive (recommended):**
```cmd
python run_digitizer.py
```

**Direct (with options):**
```cmd
python digitizer.py neet-2025.pdf 180 3 1
# Arguments: <pdf> <total> <batch_size> <start>
```

**Default (180 questions, batch=3):**
```cmd
python digitizer.py neet-2025.pdf
```

### Convert All to TipTap

```cmd
python convert_all.py
```

Converts ALL markdown JSON files to TipTap at once!

### Convert Single File

```cmd
node convert_to_tiptap.js output/md/batch_1_3.json
```

## Examples

### Example 1: First Time Use
```cmd
python run_digitizer.py

# Follow prompts:
# - Select PDF
# - Enter 180 for total questions
# - Enter 3 for batch size
# - Confirm and run
# - Convert to TipTap when asked
```

### Example 2: Resume After Interruption
```cmd
python run_digitizer.py

# It will detect existing batches and ask:
# "Resume from last batch? (y/n)"
# Choose 'y' to continue where you left off
```

### Example 3: Custom Configuration
```cmd
# 250 questions, 5 per batch
python digitizer.py exam.pdf 250 5

# 100 questions, 10 per batch, start from Q21
python digitizer.py exam.pdf 100 10 21
```

### Example 4: Batch Convert Everything
```cmd
# After generating MD files, convert all:
python convert_all.py

# It will:
# - Find all batch_*.json files
# - Convert each to TipTap
# - Show progress and summary
```

## Workflow

### Complete Workflow
```cmd
# 1. Generate markdown JSON
python run_digitizer.py
# → output/md/batch_*.json

# 2. Convert to TipTap (optional)
python convert_all.py
# → output/tiptap/batch_*_tiptap.json
```

### Resume Workflow  
```cmd
# If interrupted, just run again:
python run_digitizer.py
# It remembers your progress!
```

## Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| Total Questions | Number of questions in PDF | 180 |
| Batch Size | Questions per batch | 3 |
| Start Number | Question to start from | 1 |
| File URI | Reuse uploaded file | Auto-saved |

## Tips

💡 **Use interactive mode** - It's the easiest way!

💡 **Resume feature** - If interrupted, just run again

💡 **Batch convert** - Use `convert_all.py` to convert everything at once

💡 **Check progress** - Look in `output/md/` to see generated batches

💡 **File URI cached** - Reused automatically to save upload time

## Troubleshooting

**No PDF found?**
- Put PDF in same directory as scripts
- Or specify full path

**Want to start over?**
- Delete `output/md/*.json` files
- Run `python run_digitizer.py` again

**Conversion slow?**
- Normal for large batches
- Use smaller batch size (e.g., batch=3)

**Need help?**
```cmd
python digitizer.py
# Shows help and usage
```
