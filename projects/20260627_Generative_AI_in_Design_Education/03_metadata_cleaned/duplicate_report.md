# Duplicate Report (v0.3.1)

- **Total input**: 12
- **Unique records**: 12
- **Duplicates removed**: 0

## Deduplication Methods

1. DOI exact match (enhanced normalization)
2. Normalized title exact match
3. Title (first 50 chars) + first author + year
4. Fuzzy title (difflib >= 0.85) + same year
5. First author + year + journal similarity (difflib >= 0.80)

## Level Breakdown

- Level 1 (DOI): 0
- Level 2 (Title): 0
- Level 3 (Title+Auth+Year): 0
- Level 4 (Fuzzy): 0
- Level 5 (Auth+Year+Journal): 0

## Cross-Source Overlap

- Multi-source groups: 0/12 (0.0%)
