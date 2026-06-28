# Relevance Scoring Report

- **Total scored**: 20
- **Average score**: 0.5

## Distribution

| Level | Count | Percent |
|-------|-------|--------|
| High (>= 6) | 0 | 0.0% |
| Medium (3-5) | 4 | 20.0% |
| Low (0-2) | 11 | 55.0% |
| Exclude (< 0) | 5 | 25.0% |

## Scoring Rules
- Title match: +3 (primary), +2 (secondary)
- Abstract match: +2
- Keyword match: +2
- Non-design penalty: varies
- Document type bonus: varies
- Year bonus: +1 (post-2022 AIGC topics)

## Screening Decision Guide
- **include_candidate**: high or medium relevance → proceed to full-text review
- **maybe**: low relevance → requires manual screening
- **exclude_candidate**: very low relevance → likely exclude
- **needs_manual_check**: SAMPLE data or ambiguous scoring → human review required
