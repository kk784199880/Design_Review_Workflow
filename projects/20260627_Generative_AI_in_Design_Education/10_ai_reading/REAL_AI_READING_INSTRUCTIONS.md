# Real AI Reading — Manual Execution Instructions

**Project**: Generative AI in Design Education (Scoping Review)
**Version**: v0.4.1
**Date**: 2026-06-28

---

## Overview

You have **10 batch prompts** and need to process them through Claude and/or DeepSeek to generate **50 structured literature reading cards**.

Each batch prompt contains **5 papers**, and each paper requires AI analysis to fill the v0.4.1 JSON schema.

---

## Step-by-Step Guide

### Step 1: Open the prompt batches folder

Navigate to:

```
projects/20260627_Generative_AI_in_Design_Education/10_ai_reading/prompt_batches/
```

You will see 10 files:
- `batch_001_prompt.md`
- `batch_002_prompt.md`
- `batch_003_prompt.md`
- ...
- `batch_010_prompt.md`

---

### Step 2: Process each batch with Claude (Recommended) or DeepSeek

#### Recommended: Claude (for English abstract analysis)

Claude is best for:
- Analysing English-language academic abstracts
- Following structured JSON output schemas
- Long-context tasks (each batch prompt is ~5,000-8,000 words)
- Conservative, honest output (will not fabricate)

**How to do it:**

1. Open `batch_001_prompt.md`
2. Copy the **entire content** of the file (Ctrl+A, Ctrl+C)
3. Open **Claude** (claude.ai or Claude Code)
4. Paste the prompt (Ctrl+V)
5. Wait for Claude to generate the JSON response
6. **Copy ONLY the JSON** (from `{` to `}`)
7. Open a new text file
8. Paste the JSON
9. Save as: `10_ai_reading/ai_outputs/batch_001_output.json`
10. **Important**: Save with UTF-8 encoding!

#### For Chinese explanation / secondary verification: DeepSeek

DeepSeek can be used to:
- Provide Chinese explanations of ambiguous papers
- Cross-verify Claude's analysis
- Handle Chinese-language abstracts

**Process**: Same as Claude, but save as separate verification files or use for cross-checking.

---

### Step 3: Output File Naming Convention

Save each AI response as a separate JSON file:

| Batch | Save As |
|-------|---------|
| batch_001 | `10_ai_reading/ai_outputs/batch_001_output.json` |
| batch_002 | `10_ai_reading/ai_outputs/batch_002_output.json` |
| batch_003 | `10_ai_reading/ai_outputs/batch_003_output.json` |
| batch_004 | `10_ai_reading/ai_outputs/batch_004_output.json` |
| batch_005 | `10_ai_reading/ai_outputs/batch_005_output.json` |
| batch_006 | `10_ai_reading/ai_outputs/batch_006_output.json` |
| batch_007 | `10_ai_reading/ai_outputs/batch_007_output.json` |
| batch_008 | `10_ai_reading/ai_outputs/batch_008_output.json` |
| batch_009 | `10_ai_reading/ai_outputs/batch_009_output.json` |
| batch_010 | `10_ai_reading/ai_outputs/batch_010_output.json` |

---

### Step 4: JSON Format Requirements (CRITICAL)

Your saved file must contain **ONLY the JSON object**. Specifically:

DO:
```json
{"batch_id": "batch_001", "literature_cards": [...]}
```

DO NOT:
- Wrap in markdown fences: ~~```json ... ```~~
- Add explanatory text: ~~"Here is the response: ..."~~
- Include comments

If the AI wraps the JSON in markdown code fences, remove them before saving.

---

### Step 5: Quality Check After Each Batch

After saving each batch, quickly verify:

1. **Valid JSON**: Open the file and check it starts with `{` and ends with `}`
2. **5 cards**: Count the entries in `literature_cards` — must be exactly 5
3. **literature_id**: Each card's `literature_id` should match the input batch
4. **No markdown**: No ` ``` ` fences in the file
5. **UTF-8 encoding**: Special characters render correctly

---

### Step 6: If the AI produces malformed output

Common problems and solutions:

| Problem | Solution |
|---------|----------|
| JSON wrapped in ` ```json ``` ` | Remove the fences manually |
| AI added explanatory text | Delete everything before `{` and after `}` |
| Missing a card (4 instead of 5) | Re-prompt: "You missed paper [N]. Please include it." |
| AI invented a reference | Re-prompt: "Do NOT include papers not in this batch." |
| JSON has comments (`//`) | Remove comment lines |
| Field values are `null` | Replace with `""` for strings, `[]` for arrays |

If the output is severely malformed, re-send the batch prompt and add:
> "Output ONLY the JSON object. No markdown, no explanation. Start with `{` and end with `}`."

---

### Step 7: After All 10 Batches Are Complete

Run the import script to process all outputs:

```bash
cd Design_Review_Workflow

python scripts/import_ai_reading_outputs.py \
    --project "projects/20260627_Generative_AI_in_Design_Education"
```

This will:
1. Read all 10 `batch_XXX_output.json` files
2. Validate each card against source metadata
3. Normalize v0.4.1 schema to internal card format
4. Regenerate 50 reading cards (MD + JSON)
5. Regenerate 7 synthesis matrices
6. Regenerate revised outline (EN + CN)
7. Regenerate section writing prompts
8. Generate v0.4.1 report

---

### Step 8: Validate After Import

Run the validation script:

```bash
python scripts/validate_real_ai_reading.py \
    --project "projects/20260627_Generative_AI_in_Design_Education"
```

Check the report at:

```
10_ai_reading/summary_reports/v0.4.1_real_ai_reading_report.md
```

---

### Step 9: Check Key Reports

After import and validation, review:

1. **Validation Report**: `10_ai_reading/summary_reports/ai_output_validation_report.md`
   - Check for hallucinated DOIs, authors, years
   - Review cards needing manual check

2. **v0.4.1 Report**: `10_ai_reading/summary_reports/v0.4.1_real_ai_reading_report.md`
   - Final readiness for v0.5 writing

3. **Reading Cards**: `10_ai_reading/reading_cards/`
   - Spot-check a few MD cards for quality

4. **Synthesis Matrices**: `10_ai_reading/synthesis_matrices/`
   - Check evidence_index.xlsx has reasonable claims

---

## Recommended Workflow

### Recommended approach (hybrid):

1. **Primary**: Claude — process all 10 batches for English abstracts
2. **Secondary**: DeepSeek — spot-check 2-3 batches, cross-verify findings
3. **Final**: Human review — check all cards marked `needs_manual_check: true`

### Time estimate:

- Claude: ~2-3 minutes per batch = 20-30 minutes total
- DeepSeek cross-check: ~5 minutes per batch for 2-3 batches = 10-15 minutes
- Human review of flagged cards: ~1 hour
- **Total**: ~2 hours for complete, verified AI reading

---

## Notes

- **Never** upload or share papers that are behind paywalls — the prompts contain only metadata (title, abstract, keywords)
- **Always** verify AI outputs against original papers when possible
- **Mark** any uncertain findings for manual checking
- The `manual_check_items` field is your friend — use it liberally
- Once all 10 batches are processed and validated, the system will be `READY_FOR_V0.5_WRITING`
