# Database Strategy

## Philosophy

We prioritize **open, free, compliant** access to academic metadata. Full-text downloads are strictly limited to legally available open access content.

## Tier 1: Automated Open APIs

These are queried programmatically without authentication beyond basic rate limiting.

### OpenAlex
- **Coverage**: 250M+ works, broadest open index
- **Strengths**: Concepts, citation networks, OA status
- **Limitations**: Some abstracts missing
- **API**: `https://api.openalex.org/works`

### Crossref
- **Coverage**: 150M+ records, all DOIs
- **Strengths**: Complete DOI metadata, journal info
- **Limitations**: Limited keywords, no citation counts
- **API**: `https://api.crossref.org/works`

### Semantic Scholar
- **Coverage**: 210M+ papers, AI-enhanced
- **Strengths**: Citation graph, extracted abstracts, AI summaries
- **Limitations**: Rate limited, some coverage gaps
- **API**: `https://api.semanticscholar.org/graph/v1/paper/search`

### Unpaywall
- **Purpose**: OA status lookup only (not search)
- **Coverage**: 50M+ OA articles tracked
- **Requirements**: Email address
- **API**: `https://api.unpaywall.org/v2/{doi}`

## Tier 2: Manual Import (Institutional)

These databases require institutional subscription. Users export results manually and import via `import_local_metadata.py`.

### Web of Science (SSCI/AHCI/ESCI)
- **Export**: BibTeX, RIS, Excel (Full Record)
- **Best for**: Citation analysis, journal impact
- **Import format**: BibTeX recommended

### Scopus
- **Export**: CSV, RIS, BibTeX
- **Best for**: Broad multidisciplinary coverage
- **Import format**: CSV recommended

### CNKI / 万方 / 维普
- **Export**: Excel, BibTeX, NoteExpress
- **Best for**: Chinese-language literature
- **Import format**: Excel recommended

## Tier 3: Manual Search Templates

### Google Scholar
- No official API
- Recommendation: Use "Publish or Perish" software for bulk export
- Export to BibTeX, then import

## Rate Limiting Strategy

| Source | Requests/sec | Max/query | Delay |
|--------|-------------|-----------|-------|
| OpenAlex | 2 | 200 | 0.5s |
| Crossref | 1 | 100 | 1.0s |
| Semantic Scholar | 1 (free) / 100 (key) | 100 | 1.0s |
| Unpaywall | 0.5 | N/A | 2.0s |

## Error Handling

- Network timeouts: 30s default
- Failed requests: logged, continue with remaining sources
- No results: generates warning, doesn't crash
- Invalid data: skipped with warning log
