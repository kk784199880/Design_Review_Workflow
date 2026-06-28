# MVP Architecture

## Overview

The Design Review Workflow v0.1 follows a **pipeline architecture** where each module processes data and passes it to the next. The orchestrator (`src/main.py`) coordinates the pipeline.

## Architecture Diagram

```
User Input (CLI)
       │
       ▼
┌─────────────────┐
│  init_project   │  Interactive config → project_config dict
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ project_manager │  Creates folder structure, saves config files
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  query_builder  │  Generates DB-specific queries from topic
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│metadata_fetcher │  Fetches from APIs OR generates sample data
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  deduplicator   │  DOI → Title → Title+Author+Year dedup
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   pdf_finder    │  Unpaywall OA check, records URLs only
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ matrix_builder  │  Generates literature_matrix.xlsx + templates
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ card_generator  │  Markdown reading cards per paper
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│outline_generator│  EN/CN review outline templates
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ export refs     │  BibTeX + RIS export
└────────┬────────┘
         │
         ▼
   Project Complete
```

## Data Flow

1. **Config** (dict) → project_manager → filesystem (YAML, MD)
2. **Topic** (str) → query_builder → queries (dict[str, str])
3. **Queries** → metadata_fetcher → records (list[dict])
4. **Records** → deduplicator → unique_records (list[dict])
5. **Unique records** → pdf_finder → enriched_records (list[dict])
6. **Enriched** → matrix_builder → Excel files
7. **Enriched** → card_generator → Markdown files
8. **Config** → outline_generator → Markdown templates
9. **Records** → reference exporter → BibTeX/RIS files

## Key Design Decisions

1. **No database**: All state in filesystem. Project folders are self-contained.
2. **Standardized metadata**: All sources map to 15 standard fields.
3. **Graceful degradation**: If API fails, system continues with partial data.
4. **Sample data mode**: Enables testing without network or API keys.
5. **Prompt export**: AI features work without API keys by exporting prompts to markdown.

## Extension Points

- Add new database: Subclass in `metadata_fetcher.py`, add to `fetch_map`
- Add new review type: Add template in `outline_generator.py` OUTLINES dict
- Add new AI backend: Implement `_call_<backend>()` in `ai_interface.py`
- Add new output format: Add method in `main.py` export section
