import os
import sys
import time
import json
import logging
import re
from datetime import datetime
from dotenv import load_dotenv
from google import genai
from google.genai import types

# ==========================================
# 0. SYSTEM CONFIGURATION
# ==========================================
sys.setrecursionlimit(2000)
load_dotenv()

# Setup Logging
log_filename = "digitizer_debug.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(log_filename, mode='a', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# ==========================================
# 1. API CONFIG
# ==========================================
API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL_ID = os.environ.get("GEMINI_MODEL_ID", "gemini-2.5-flash")

BATCH_SIZE = 3
TOTAL_QUESTIONS = 180

if not API_KEY:
    logger.critical("❌ Error: GEMINI_API_KEY not found in .env file.")
    sys.exit(1)

client = genai.Client(api_key=API_KEY)

# ==========================================
# 2. SYSTEM PROMPT (SIMPLIFIED TO REDUCE TOKEN USAGE)
# ==========================================
SYSTEM_INSTRUCTION = r"""You are an expert AI assistant specializing in educational content digitization. Your task is to convert question paper content (provided as text or images) into a structured JSON format where the question and answer fields use Markdown.

OBJECTIVE
Analyze the question input (text or images) and generate a JSON output following the structure below.

TOP-LEVEL JSON STRUCTURE
{
  "question": "Markdown representing the question text, images, diagrams, and options",
  "answer": "Markdown representing the structured solution",
  "metadata": {
    "difficulty": "easy | medium | hard",
    "marks": <number>,
    "slug": "kebab-case",
    "exam_appearances": ["<Year>"],
    "tags": ["Organic Chemistry", "Aldehydes"],
    "topic": "Aldehydes & Ketones"
  }
}

MARKDOWN RULES
1. Math Equations:
   Inline math: $...$
   Display math:
   $$
   ...
   $$

2. Chemistry:
   Use \ce{...} within math.

3. Chemical Structures:
   Molecules or reactions must use SMILES inside:
   ```\`\`\`smiles
   CCO
   ```\`\`\`

4. Complex Figures:
   If a figure cannot be rendered in ASCII, insert:
   [Diagram: Description]

5. ASCII Diagrams:
   ```\`\`\`ascii
   (diagram)
   ```\`\`\`

6. Options:
   Use ordered lists:
   1. Option A
   2. Option B

7. Tables:
   Must be real Markdown tables, not lists.

ANSWER FORMAT (SUBJECT-SPECIFIC)

🧮 MATH FORMAT
### ✅ Correct Answer
Option (X)

### 🧠 Concept
One-line key theorem or identity.

### 🔑 Key Steps
- Step 1
- Step 2
- Step 3

### 💡 Micro-Conclusion
One-line final reasoning.

### 🏁 Final Summary
$$ \boxed{ \text{Final result} } $$

⚡ PHYSICS FORMAT
### ✅ Correct Answer
Option (X)

### 🧠 Concept
One-line trigger formula.

### 🔑 Key Steps
- Step 1
- Step 2
- Step 3

### 💡 Micro-Conclusion
One-line decision.

### 🏁 Final Summary
$$ \boxed{ \text{Final answer} } $$

🧪 CHEMISTRY FORMAT
### ✅ Correct Answer
Option (X)

### 🧠 Concept
One-line rule or mechanism.

### 🔑 Key Steps
- Key point 1
- Key point 2
- Key comparison

### 💡 Micro-Conclusion
One-line conclusion.

### 🏁 Final Summary
$$ \boxed{ \text{Final chemical result} } $$

🧬 BIOLOGY FORMAT
### ✅ Correct Answer
Option (X)

### 🧠 Core Fact
One NCERT fact.

### 🔑 Key Identifiers
- Keyword 1
- Keyword 2

### 🏁 Final Summary
Single-sentence summary.

📚 OTHER SUBJECTS FORMAT
### ✅ Correct Answer
Option (X)

### 🧠 Concept
Definition or rule.

### 🔑 Key Points
Short elimination or logic.

### 🏁 Final Summary
One-line summary.

METADATA RULES
- Difficulty: infer based on complexity.
- Marks: default = 4.
- Slug: kebab-case from question theme.
- Tags: conceptual tags only (no exam/subject labels).
- Topic: one specific topic.

OUTPUT INSTRUCTIONS
1. Analyze the question carefully.
2. Identify the subject.
3. Produce the JSON structure.
4. Ensure question and answer use Markdown.
5. Use SMILES for chemical structures.
6. Use ordered lists for options.
7. Follow all formatting rules exactly.

ACCURACY REQUIREMENT
These questions are available online.
Do not hallucinate.
Use verified NEET sources only.

END OF PROMPT
"""

# ==========================================
# 3. PARSING FUNCTION (JSON Format)
# ==========================================
def parse_response(text):
    """
    Parses the JSON output from the LLM.
    """
    text = text.strip()
    
    # Remove markdown code fences if present
    if text.startswith("```"):
        text = re.sub(r'^```json\s*', '', text)
        text = re.sub(r'^```\s*', '', text)
        text = re.sub(r'\s*```$', '', text)
        text = text.strip()
    
    # Try to parse as JSON directly
    try:
        json_data = json.loads(text)
        
        # Validate that it's a list
        if not isinstance(json_data, list):
            raise ValueError("Expected a JSON array of questions")
        
        # Validate each question has required fields
        for idx, item in enumerate(json_data):
            if not isinstance(item, dict):
                raise ValueError(f"Question {idx + 1} is not a JSON object")
            if "question" not in item:
                raise ValueError(f"Question {idx + 1} missing 'question' field")
            if "answer" not in item:
                raise ValueError(f"Question {idx + 1} missing 'answer' field")
            if "metadata" not in item:
                raise ValueError(f"Question {idx + 1} missing 'metadata' field")
        
        # Return formatted JSON string
        return json.dumps(json_data, indent=2, ensure_ascii=False)
        
    except json.JSONDecodeError as e:
        logger.error(f"❌ JSON parsing error: {e}")
        logger.error(f"Response length: {len(text)} characters")
        # Save full error for debugging
        with open(f"error_parse_{int(time.time())}.txt", "w", encoding="utf-8") as f:
            f.write(text)
        logger.error(f"Full response saved to error_parse_{int(time.time())}.txt")
        raise ValueError(f"Invalid JSON response: {e}")

# ==========================================
# 4. FILE HANDLING
# ==========================================
def get_file_reference(pdf_path, existing_uri=None):
    if existing_uri:
        try:
            file_ref = client.files.get(name=existing_uri)
            logger.info(f"Resuming with file: {file_ref.name}")
            return file_ref
        except Exception:
            logger.error(f"File {existing_uri} expired.")
            sys.exit(1)

    logger.info(f"Uploading {pdf_path}...")
    file_ref = client.files.upload(file=pdf_path)

    while file_ref.state.name == "PROCESSING":
        logger.info("Processing...")
        time.sleep(2)
        file_ref = client.files.get(name=file_ref.name)

    logger.info(f"File Ready: {file_ref.name}")
    return file_ref

# ==========================================
# 5. SAVE JSON BATCH
# ==========================================
def save_batch(batch_data, start, end):
    # Create output directory if it doesn't exist
    output_dir = os.path.join("output", "md")
    os.makedirs(output_dir, exist_ok=True)
    
    filename = os.path.join(output_dir, f"batch_{start}_{end}.json")
    with open(filename, "w", encoding="utf-8") as f:
        f.write(batch_data)
    logger.info(f"Saved: {filename}")

# ==========================================
# 6. MAIN PIPELINE
# ==========================================
def run_pipeline(pdf_path, existing_uri=None, start_question=1):
    file_ref = get_file_reference(pdf_path, existing_uri)

    logger.info("Starting Extraction Loop...")
    logger.info(f"Model: {MODEL_ID}")

    for start in range(start_question, TOTAL_QUESTIONS + 1, BATCH_SIZE):
        end = min(start + BATCH_SIZE - 1, TOTAL_QUESTIONS)
        logger.info(f"\n=== Extracting Q{start}-{end} ===")

        prompt_text = f"Extract Questions {start} to {end}. Output ONLY valid JSON with no extra text."

        try:
            response = client.models.generate_content(
                model=MODEL_ID,
                contents=[file_ref, prompt_text],
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    response_mime_type="application/json",  # Force JSON output
                    temperature=0.0
                )
            )

            if response.text:
                try:
                    json_output = parse_response(response.text)
                    save_batch(json_output, start, end)
                except Exception as e:
                    logger.error(f"❌ Parsing Error for Q{start}-{end}: {e}")
                    # Save full response for debugging
                    error_file = f"error_{start}_{end}.txt"
                    with open(error_file, "w", encoding="utf-8") as f:
                        f.write(response.text)
                    logger.info(f"Full response saved to {error_file}")
            else:
                logger.warning(f"No response for Q{start}-{end}")

        except Exception as e:
            logger.error(f"❌ ERROR processing Q{start}-{end}: {e}")
            logger.info("Retrying in 10 seconds...")
            time.sleep(10)

# ==========================================
# 7. ENTRY POINT
# ==========================================
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python digitizer.py <filename.pdf> [total_questions] [batch_size] [start_num] [file_uri]")
        print()
        print("Arguments:")
        print("  filename.pdf     - PDF file to process")
        print("  total_questions  - Total number of questions (default: 180)")
        print("  batch_size       - Questions per batch (default: 3)")
        print("  start_num        - Starting question number (default: 1)")
        print("  file_uri         - Reuse uploaded file URI (optional)")
        print()
        print("Example:")
        print("  python digitizer.py neet-2025.pdf 180 3 1")
        print()
        print("💡 TIP: Use run_digitizer.py for interactive mode!")
        sys.exit(1)

    pdf_filename = sys.argv[1]
    
    # Parse optional arguments with defaults
    if len(sys.argv) >= 3:
        TOTAL_QUESTIONS = int(sys.argv[2])
    if len(sys.argv) >= 4:
        BATCH_SIZE = int(sys.argv[3])
    
    start_q = int(sys.argv[4]) if len(sys.argv) >= 5 else 1
    file_uri = sys.argv[5] if len(sys.argv) >= 6 else None

    if not os.path.exists(pdf_filename):
        logger.error(f"❌ File not found: {pdf_filename}")
    else:
        logger.info(f"Configuration: Total={TOTAL_QUESTIONS}, Batch={BATCH_SIZE}, Start={start_q}")
        run_pipeline(pdf_filename, existing_uri=file_uri, start_question=start_q)
