# Duplicate Report (v0.3.2)

- **Date**: 2026-06-27T23:37:24.259682
- **Total input**: 200
- **Unique records**: 200
- **Duplicates removed**: 0
- **Deduplication rate**: 0.0%

## Methods Applied (Conservative 5-Level)
1. DOI exact match (case-insensitive, normalized)
2. Normalized title exact match (lowercase, no punctuation, collapsed whitespace)
3. Title similarity >= 0.94 + same year
4. Title similarity >= 0.90 + same first author + year ±1
5. DOI missing + title similarity >= 0.88 + same journal + year

## Note
- All confirmed duplicate records have been saved to `duplicate_pairs.xlsx`
- Duplicate groups (with primary records) saved to `duplicate_groups.xlsx`
- Potential duplicates (below confirmed threshold) saved to `potential_duplicate_pairs.xlsx`
- Potential duplicates are NOT auto-merged — they go to manual review
- Cross-source overlap analysis saved to `cross_source_overlap.xlsx`
