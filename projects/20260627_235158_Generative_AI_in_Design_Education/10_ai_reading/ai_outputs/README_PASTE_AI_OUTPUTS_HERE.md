# AI Outputs Directory

Paste your Claude / DeepSeek / ChatGPT JSON outputs here.

## Instructions

1. Copy a batch prompt from `../prompt_batches/batch_XXX_prompt.md`
2. Paste it into Claude / DeepSeek / ChatGPT
3. Copy the AI's JSON response
4. Save it here as `batch_001_output.json`, `batch_002_output.json`, etc.
5. Run the import script:

```
python scripts/import_ai_reading_outputs.py --project "projects/Your_Project"
```

## File Naming Convention

- `batch_001_output.json` — AI output for batch 1
- `batch_002_output.json` — AI output for batch 2
- ...

## JSON Format Required

Each file must contain:

```json
{
  "literature_cards": [
    {
      "literature_id": "LIT_XXX",
      "title": "...",
      "research_object": "...",
      ...
    }
  ]
}
```

## Validation

After import, the validator checks:
- literature_id matches source records
- No hallucinated DOIs or authors
- All required fields present
- Confidence levels are reasonable

See `../summary_reports/ai_output_validation_report.md` for results.
