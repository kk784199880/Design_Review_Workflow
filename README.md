# Design Review Workflow (设计学文献综述工作流)

A systematic literature review workflow system for SSCI/AHCI/Scopus design research papers, with AI-assisted analysis and writing support.

## Project Goals

Automate the mechanical aspects of academic literature reviews so researchers can focus on critical thinking, synthesis, and writing. This tool is specifically optimized for design research fields targeting high-impact journals (SSCI/AHCI/Scopus).

## Current Version: v0.3.2

### Implemented Features

| Feature | Status | Description |
|---------|--------|-------------|
| Project initialization | Done | Interactive CLI, auto-creates 11-subdirectory structure |
| Search query builder | Done | Generates queries for 6 databases (EN/CN) |
| Metadata fetching | Done | OpenAlex + Crossref + Semantic Scholar (live APIs) |
| Real API integration | Done | OpenAlex inverted_index, Crossref HTML cleaning, date filters |
| Deduplication | Done | 5-level conservative: DOI/title/similarity/author-year/journal |
| Data mode separation | Done | Sample vs Real, never silently fall back |
| OA PDF discovery | Done | Unpaywall OA status, detailed fields, optional OA PDF download |
| Record verification | Done | 10-field validation, verification report |
| Relevance scoring | Done | Rule-based scoring from YAML, 20+ design-specific terms |
| Classification | Done | Theme/method/theory keyword matching from YAML rules |
| PRISMA flow | Done | Statistics, markdown, and SVG diagram (no graphviz) |
| Visualization | Done | 6 publication charts + descriptive statistics XLSX (matplotlib) |
| Literature matrix | Done | Excel matrix with 30+ fields including quality layer |
| Reading cards | Done | Markdown card per paper, batch generation |
| Review outlines | Done | EN/CN templates for 4 review types |
| AI prompt package | Done | 6 structured prompts for LLM-assisted review |
| Reference export | Done | BibTeX and RIS export |
| Local import | Done | CNKI/WoS/Scopus exported files (Excel, CSV, BibTeX, RIS) |
| Search log | Done | Excel log with per-database tracking |
| Writing templates | Done | EN + CN section templates |
| Data Quality Audit | Done | Comprehensive audit report (MD+XLSX), 10 quality checks |
| Cross-Source Overlap | Done | Overlap analysis with pairwise counts, XLSX export |
| Candidate Pools | Done | 4 ranked pools, quality-scored, capped at 50 |
| **Potential duplicates** | **v0.3.2** | Flagged not auto-merged, go to manual review |
| **v0.4 AI manifest** | **v0.3.2** | 15-item handoff manifest for v0.4 AI reading phase |

### New in v0.3.2

- **Conservative dedup thresholds**: L3 >= 0.94 (title+year), L4 >= 0.90 (title+author+year±1), L5 >= 0.88 (title+journal+year, no DOI). Thresholds below confirmed (0.80/0.75/0.75) flag as `potential_duplicate` — NOT auto-merged, go to manual review
- **Potential duplicate tracking**: New fields `potential_duplicate_group_id` and `potential_duplicate_of` on records. New export `potential_duplicate_pairs.xlsx` for researcher judgment
- **AI reading pool capped at 50**: Quality-scored prioritization (relevance + title + year + journal + abstract + DOI + OA PDF + non-sample). Fills from medium relevance if high < 50
- **Renamed priorities**: `priority_1_core` (high+OA+abstract+DOI), `priority_2_supporting` (high+OA), `priority_3_manual_check` (remaining top 50)
- **v0.4 AI reading manifest**: Auto-generated `07_candidate_pools/v0.4_ai_reading_input_manifest.md` with 15 informational sections (topic, time range, databases, pool counts, priority counts, metadata completeness, OA PDF availability, manual download count, excluded summary, file paths, quality gates, handoff checklist)
- **Enhanced exports**: `duplicate_pairs.xlsx`, `duplicate_groups.xlsx`, `cross_source_overlap.xlsx` in `03_metadata_cleaned/`
- **72 tests**: Up from 65, covering 10 test files

### New in v0.3.1 (previously)

- **Semantic Scholar integration**: Third live API source enabled, year filtering
- **Relevance scoring**: Rule-based (not AI), configurable in `config/relevance_rules.yaml`
- **Classification**: 9 themes, 11 methods, 10 theories via keyword matching in `config/classification_rules.yaml`
- **PRISMA 2020 flow diagram**: Raw SVG with 4-phase layout, XLSX statistics, markdown report
- **Visualization**: 6 matplotlib charts (year, source, relevance, doc type, OA, journal)
- **Descriptive statistics**: Multi-sheet XLSX (Overview, Year, Source, Relevance, OA)
- **Enhanced PDF finder**: Detailed Unpaywall fields, OA PDF download with validation, unavailable report
- **Quality pipeline**: `run_quality_pipeline.py` runs Steps 7-10 on existing projects
- **Full real pipeline**: `run_full_real_pipeline.py` with all 3 sources + quality layer
- **41 tests**: Comprehensive test suite across 7 modules

## Quick Start

### Prerequisites
- Python 3.9+ (tested on 3.12)
- pip

### Setup

```bash
cd Design_Review_Workflow

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment (optional)
copy .env.example .env
# Edit .env with your Unpaywall email for OA lookups
```

## Usage

### 1. Sample Demo (no network required)

```bash
python scripts/run_demo.py --sample
```

Creates a demo project with 12 sample records. All outputs generated but marked as SAMPLE DATA.

### 2. Real Literature Search (OpenAlex + Crossref)

```bash
python scripts/run_real_search.py --topic "Generative AI in Design Education" \
    --review-type "Scoping Review" --start-year 2015 --end-year 2026 --max-results 50
```

Queries OpenAlex and Crossref live APIs.

### 3. Full Pipeline (all sources + quality layer)

```bash
python scripts/run_full_real_pipeline.py --topic "Generative AI in Design Education" \
    --review-type "Scoping Review" --start-year 2015 --end-year 2026 --max-results 100
```

Queries OpenAlex + Crossref + Semantic Scholar, runs relevance scoring, classification, PRISMA, and visualization.

### 4. Quality Pipeline (on existing project)

```bash
python scripts/run_quality_pipeline.py --project-dir projects/Your_Project
```

Runs Steps 7-10 (Relevance → Classification → PRISMA → Charts) on an existing project.

### 5. Data Quality Audit (on existing project)

```bash
python scripts/run_data_audit.py --project-dir projects/Your_Project
```

Generates `data_quality_audit_report.md` and `data_quality_audit.xlsx` with field completeness, DOI quality, distribution analysis, and quality score.

### 6. Run Tests

```bash
pytest
```

72 tests covering deduplication (5-level conservative), potential duplicates, data quality audit, candidate pools (quality-scored, capped), project management, query building, relevance scoring, classification, PRISMA, and verification.

### 4. Interactive Project Creation

```bash
python scripts/init_project.py
```

### 5. Import Local Metadata

```bash
python scripts/import_local_metadata.py projects/20260627_MyProject/ data/cnki_export.xlsx
```

Supports: Excel, CSV, BibTeX, RIS, JSON files from CNKI, WoS, Scopus, or other databases.

## Workflow Steps (13 Steps)

1. **Init**: Creates project folder with all subdirectories
2. **Query**: Generates database-specific search queries
3. **Fetch**: Retrieves metadata from OpenAlex + Crossref + Semantic Scholar (or sample data)
4. **Deduplicate**: 5-level dedup with group tracking and cross-source overlap
5. **OA Check**: Checks open access status (Unpaywall if email configured)
6. **Verify**: 10-field validation, per-record status
7. **Relevance**: Rule-based scoring (high/medium/low/exclude) from YAML rules
8. **Classify**: Theme, method, and theory classification
9. **PRISMA**: Flow diagram (SVG), statistics (XLSX), and markdown report
10. **Visualize**: 6 publication charts + descriptive statistics
11. **Outputs**: Literature matrix, reading cards, outlines, AI prompts, exports
12. **Audit**: Data quality audit (field completeness, DOI validity, distribution, quality score)
13. **Candidate Pools**: 4 ranked pools (final, AI reading, manual review, excluded)

## Database Strategy

### Free / Open APIs (automated retrieval)

| Database | API Type | Rate Limit | Notes |
|----------|----------|------------|-------|
| OpenAlex | Free, no key | ~2 req/s | Largest open academic index |
| Crossref | Free polite pool | ~1 req/s | DOI registry, broad coverage |
| Semantic Scholar | Free tier | 100 req/5min | AI-enhanced metadata, year filtering |
| Unpaywall | Email required | ~0.5 req/s | OA status lookup only |

### Manual Import (institutional access required)

| Database | Access | Export Format |
|----------|--------|---------------|
| Web of Science | Institutional subscription | BibTeX, RIS, Excel |
| Scopus | Institutional subscription | CSV, RIS |
| Google Scholar | Free (no official API) | BibTeX (via Publish or Perish) |
| CNKI / 知网 | Institutional subscription | Excel, BibTeX |
| 万方 | Institutional subscription | Excel, BibTeX |
| 维普 | Institutional subscription | Excel, BibTeX |

## Compliance & Ethics

### We Do NOT:
- Fabricate or generate fake literature citations
- Bypass paywalls or institutional access controls
- Download copyrighted full-text PDFs without authorization
- Scrape or crawl databases that prohibit automated access
- Present sample/demo data as real research results
- Silently fall back from real to sample data

### We DO:
- Use only open APIs and open access metadata
- Respect API rate limits and terms of service
- Clearly mark all sample/demo data as SAMPLE
- Save only metadata (not full text) by default
- Require user confirmation before any PDF download
- Base AI-generated content on real paper analysis

## Project Structure

```
Design_Review_Workflow/
├── config/              # Configuration files (4 YAML)
├── src/                 # Source modules (14 Python files)
│   ├── main.py          # Workflow orchestrator (11 steps)
│   ├── config_loader.py # Config management
│   ├── project_manager.py # Project creation (11 subdirectories)
│   ├── query_builder.py # Search query generation (6 databases)
│   ├── metadata_fetcher.py # OpenAlex + Crossref + Semantic Scholar
│   ├── deduplicator.py  # 3-level deduplication
│   ├── pdf_finder.py    # OA PDF discovery + download
│   ├── relevance_scorer.py # Rule-based relevance scoring
│   ├── classifier.py    # Theme/method/theory classification
│   ├── prisma_builder.py # PRISMA flow (XLSX/MD/SVG)
│   ├── visualizer.py    # matplotlib charts + statistics
│   ├── data_quality_auditor.py # Data quality audit (v0.3.1)
│   ├── candidate_pool_builder.py # Candidate pool builder (v0.3.1)
│   ├── matrix_builder.py # Excel matrix generation (30+ fields)
│   ├── card_generator.py # Reading card generation
│   ├── outline_generator.py # EN/CN outline templates
│   ├── ai_interface.py  # AI/LLM interface
│   ├── verifier.py      # Record validation (10 checks)
│   └── utils.py         # Utilities
├── scripts/             # CLI scripts (7 Python files)
│   ├── init_project.py  # Interactive setup
│   ├── run_demo.py      # Demo (--sample / --real)
│   ├── run_real_search.py # Production real search (OA+CR)
│   ├── run_full_real_pipeline.py # Full pipeline (OA+CR+S2+quality)
│   ├── run_quality_pipeline.py # Quality layer (Steps 7-12)
│   ├── run_data_audit.py # Data quality audit (v0.3.1)
│   ├── find_oa_pdfs.py  # OA PDF lookup + optional download
│   └── import_local_metadata.py # File import
├── tests/               # Unit tests (72 tests in 10 files)
├── data/                # Sample and reference data
├── projects/            # Generated review projects
├── docs/                # Documentation (5 files)
├── requirements.txt     # Python dependencies
├── .env.example         # Environment template
└── README.md            # This file
```

## Future Roadmap

### v0.4 - AI-Assisted Analysis
- Live Claude/DeepSeek/OpenAI API calls
- Batch paper summarization
- AI-assisted theme clustering and gap analysis
- Co-citation network export (for VOSviewer/CiteSpace)

### v0.5 - Writing & Chinese Database Support
- Automatic section drafting from matrix data
- Citation suggestion engine
- CNKI export format parser improvements
- Chinese keyword processing and bilingual outputs
- Reference formatting (APA/MLA/Chicago)

### v1.0 - Full Release
- Web UI with Streamlit or Gradio
- Multi-user project management
- Zotero sync integration
- 100+ test suite

## License

MIT License

## Citation

If you use this tool in your research, please cite:
```
Design Review Workflow v0.3.2 (2026)
A literature review workflow system for design research.
https://github.com/your-org/design-review-workflow
```
