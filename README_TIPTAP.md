# Markdown to TipTap JSON Converter

This tool converts question and answer markdown content from JSON batch files into TipTap JSON format using `@tiptap/markdown`.

## Installation

```bash
npm install
```

## Usage

### Basic Usage

Convert a batch JSON file to TipTap JSON:

```bash
node convert_to_tiptap.js batch_1_3.json
```

This will create `batch_1_3_tiptap.json` with the converted content.

### Custom Output File

Specify a custom output filename:

```bash
node convert_to_tiptap.js batch_1_3.json output.json
```

## Input Format

The script expects JSON files created by `digitizer.py` with the following structure:

```json
[
  {
    "question": "(markdown content)",
    "answer": "(markdown content)",
    "metadata": {
      "difficulty": "medium",
      "marks": 4,
      "slug": "question-slug",
      "exam_appearances": ["2025"],
      "tags": ["Topic"],
      "topic": "Specific Topic"
    }
  }
]
```

## Output Format

The output will be TipTap JSON format:

```json
[
  {
    "question": {
      "type": "doc",
      "content": [...]
    },
    "answer": {
      "type": "doc",
      "content": [...]
    },
    "metadata": {...}
  }
]
```

## Features

✅ **Math Support**: Converts `$...$` (inline) and `$$...$$` (block) to TipTap math nodes  
✅ **Images**: Handles `![alt](src)` markdown images  
✅ **Links**: Converts markdown links to TipTap link nodes  
✅ **Lists**: Supports both ordered and unordered lists  
✅ **Headings**: Converts all heading levels (h1-h6)  
✅ **Code Blocks**: Preserves code formatting  
✅ **Text Formatting**: Bold, italic, underline, inline code, superscript, subscript, highlight  
✅ **Text Alignment**: Supports left, center, right, and justify alignment  
✅ **Tables**: Full table support with headers, rows, and cells  

### Supported TipTap Extensions

- **StarterKit**: Core editing features (paragraphs, headings, lists, blockquotes, code blocks, bold, italic, etc.)
- **Image**: Inline and block images with base64 support
- **Link**: Hyperlinks with custom attributes
- **Underline**: Underlined text
- **TextAlign**: Text alignment (left, center, right, justify)
- **Superscript**: Superscript text (e.g., x²)
- **Subscript**: Subscript text (e.g., H₂O)
- **Highlight**: Highlighted text with multicolor support
- **Placeholder**: Placeholder text for empty content
- **Table**: Tables with resizable columns
- **TableRow**: Table row components
- **TableHeader**: Table header cells
- **TableCell**: Table body cells
- **Mathematics**: LaTeX math rendering with KaTeX
- **MoleculeDiagram**: Custom extension for chemical molecule diagrams (SMILES notation)
- **ReactionDiagram**: Custom extension for chemical reaction diagrams (reaction SMILES)

### Custom Chemistry Extensions

The converter supports custom chemistry notation through TipTap extensions:

**MoleculeDiagram**:
- Renders molecular structures from SMILES notation
- Supports optional captions
- Stores data in `data-smiles` and `data-caption` attributes

**ReactionDiagram**:
- Renders chemical reactions from reaction SMILES (reactants>>products)
- Supports reagents, conditions, and yield information
- Stores data in `data-reaction-smiles`, `data-reagents`, `data-conditions`, and `data-yield` attributes


## Workflow Integration

After running `digitizer.py` to extract questions:

```bash
# 1. Run digitizer to create batch JSON files
python digitizer.py neet-2025.pdf

# 2. Convert markdown to TipTap JSON
node convert_to_tiptap.js batch_1_3.json

# 3. Use the TipTap JSON in your application
```

## Example

```bash
# Process a batch file
node convert_to_tiptap.js batch_1_3.json

# Output:
# 🚀 Markdown to TipTap JSON Converter
# =====================================
# 
# 📄 Processing: batch_1_3.json
#   ✓ Converting question 1/3
#   ✓ Converting question 2/3
#   ✓ Converting question 3/3
# ✅ Saved: batch_1_3_tiptap.json
#    Converted 3 questions
# 
# ✨ Conversion complete! Processed 3 questions.
```

## Troubleshooting

### Math not rendering correctly
- Ensure your markdown has proper `$` delimiters around math expressions
- Example: `$\\frac{dy}{dx}$` not `\\frac{dy}{dx}`

### Images not appearing
- Verify image paths are correct in the markdown
- Use format: `![description](path/to/image.png)`
