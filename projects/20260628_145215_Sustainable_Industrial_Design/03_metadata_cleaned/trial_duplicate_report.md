# Duplicate Report (v0.3.2)

## Summary

- **Total input**: 20
- **Unique records**: 20
- **Confirmed duplicates**: 0
- **Potential duplicates flagged**: 0

## Confirmed Dedup Thresholds

- L3: Title similarity >= 0.94 + same year
- L4: Title similarity >= 0.9 + same first author + year ±1
- L5: DOI missing + title similarity >= 0.88 + same journal + year

## Note
- Matches below confirmed thresholds are flagged as `potential_duplicate`
- Potential duplicates go to `manual_review_pool` — researcher must decide
- No records are auto-removed based on fuzzy matching alone

## Level Breakdown

- Level 1 (DOI): 0
- Level 2 (Title exact): 0
- Level 3 (Title>=.94+Yr): 0
- Level 4 (Title>=.90+Auth+Yr±1): 0
- Level 5 (NoDOI+Title>=.88+Jrnl+Yr): 0
- Potential duplicates flagged: 0

## Cross-Source Overlap

- Multi-source groups: 0
