# Workflow Design

## Review Methodology Support

This workflow supports four review methodologies:

### 1. Scoping Review (Default)
- Maps breadth of literature
- Identifies knowledge gaps
- Framework: Arksey & O'Malley (2005)
- Best for: New/emerging topics, heterogeneous literature

### 2. Systematic Review
- Comprehensive, reproducible synthesis
- Requires PRISMA 2020 guidelines
- Best for: Focused research questions, mature topic areas

### 3. Bibliometric Review
- Quantitative publication analysis
- Co-citation, co-authorship, keyword networks
- Tools: VOSviewer, CiteSpace, Bibliometrix
- Best for: Large datasets, mapping research landscapes

### 4. Narrative Review
- Traditional thematic synthesis
- Flexible structure
- Best for: Critical commentary, theory development

## Screening Process

### Level 1: Title/Abstract Screening
- Automated: Keyword filtering
- Manual: Title relevance check

### Level 2: Full-Text Screening
- Automated: OA availability check
- Manual: Full paper evaluation

### Decision Recording
Each paper's screening decision is recorded in:
- `literature_matrix.xlsx` → Inclusion_Decision column
- `screening_candidates.xlsx` → After screening
- `screening_excluded.xlsx` → Excluded with reasons

## Data Extraction

### Automated Fields
- Bibliographic data (title, authors, year, journal, DOI)
- Citation count
- Open access status
- Source database

### Manual/AI Fields (to be completed)
- Research method classification
- Theoretical framework
- Sample/data description
- Key findings summary
- Relevance to design research
- Theme assignment

## Quality Workflow Tips

1. **Always review search terms** in `search_strategy.md` before running queries
2. **Check raw data** in `02_metadata_raw/` for obvious errors
3. **Screen systematically** - don't skip inclusion/exclusion criteria
4. **Fill reading cards** for all included papers before writing
5. **Use the matrix** for cross-paper comparison and theme discovery
6. **Export AI prompts** and get AI assistance for thematic analysis
