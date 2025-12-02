# 🚀 Super Easy Converter Commands

## Shortest Commands (Recommended)

### Convert Everything
```cmd
npm run convert:all
```

### Convert Latest Batch
```cmd
npm run convert:latest
```

### Interactive Mode
```cmd
npm run convert:interactive
```

---

## Quick Convert Commands

All these are SHORT and EASY to type!

### Convert All Files
```cmd
node quick-convert.js all
# or short version:
node quick-convert.js a
```

### Convert Single Batch
```cmd
node quick-convert.js single 3
# Converts batch_*_3.json

# Short version:
node quick-convert.js s 3
```

### Convert Range
```cmd
node quick-convert.js range 1 10
# Converts batches 1 through 10

# Short version:
node quick-convert.js r 1 10
```

### Convert Latest Only
```cmd
node quick-convert.js latest
# or:
node quick-convert.js l
```

### Convert Specific File
```cmd
node quick-convert.js file output/md/batch_1_3.json
```

---

## Interactive Mode (Guided)

```cmd
node convert.js
```

This will:
- Show menu of options
- Let you pick single/all/range
- Guide you through selection
- Show progress

---

## Comparison

### Old Way (Long) ❌
```cmd
node convert_to_tiptap.js output/md/batch_1_3.json
```

### New Way (Short) ✅
```cmd
npm run convert:latest
# or
node quick-convert.js l
```

**That's it! Much easier!**

---

## Examples

### Example 1: Convert Everything
```cmd
npm run convert:all
```
Output:
```
🔄 Converting 60 files...
[1/60] batch_1_3.json... ✅
[2/60] batch_4_6.json... ✅
...
✅ 60/60 converted successfully
```

### Example 2: Convert Just Last Batch
```cmd
npm run convert:latest
```
Output:
```
🔄 Converting output/md/batch_178_180.json...
✅ Done
```

### Example 3: Convert Specific Range
```cmd
node quick-convert.js range 1 20
```
Output:
```
🔄 Converting 20 files...
[1/20] batch_1_3.json... ✅
...
✅ 20/20 converted
```

### Example 4: Interactive Selection
```cmd
node convert.js
```
Output:
```
📝 Markdown → TipTap Converter - Interactive Mode

📦 Found 60 markdown files

🔧 Conversion Mode:
  1. Convert single file
  2. Convert all files
  3. Convert range (e.g., batch 1-10)

Select mode (1-3): _
```

---

## All Commands Summary

| Command | Description |
|---------|-------------|
| `npm run convert:all` | Convert everything (easiest) |
| `npm run convert:latest` | Convert latest only |
| `npm run convert:interactive` | Interactive mode |
| `node quick-convert.js a` | Convert all (short) |
| `node quick-convert.js l` | Latest (short) |
| `node quick-convert.js s <num>` | Single batch |
| `node quick-convert.js r <start> <end>` | Range |

---

## Help

```cmd
node quick-convert.js help
```

Shows all available commands and examples!
