# Data Quality Audit Report

**Version**: v0.3.3
**Timestamp**: 2026-06-28T15:18:01.466518
**Total Records**: 69
**Overall Quality Score**: B

## Field Completeness

| Field | Filled | Missing | Fill Rate |
|-------|--------|---------|----------|
| title | 69 | 0 | 100.0% |
| authors | 66 | 3 | 95.7% |
| year | 69 | 0 | 100.0% |
| journal | 69 | 0 | 100.0% |
| abstract | 25 | 44 | 36.2% |
| keywords | 10 | 59 | 14.5% |
| doi | 69 | 0 | 100.0% |
| url | 69 | 0 | 100.0% |
| source_database | 69 | 0 | 100.0% |
| citation_count | 45 | 24 | 65.2% |
| open_access_status | 69 | 0 | 100.0% |
| pdf_url | 58 | 11 | 84.1% |
| document_type | 69 | 0 | 100.0% |
| language | 69 | 0 | 100.0% |
| Relevance_Level | 69 | 0 | 100.0% |
| Review_Theme | 69 | 0 | 100.0% |
| Research_Method | 69 | 0 | 100.0% |
| Theory_Framework | 69 | 0 | 100.0% |
| Classification_Confidence | 69 | 0 | 100.0% |

## DOI Quality

- **Valid**: 69
- **Invalid**: 0
- **Missing**: 0
- **Valid rate**: 100.0%

## Year Distribution

- **Range**: 2015 – 2026
- **Missing**: 0
- **Out of range**: 0

| Year | Count |
|------|-------|
| 2015 | 7 |
| 2016 | 5 |
| 2017 | 8 |
| 2018 | 7 |
| 2019 | 2 |
| 2020 | 7 |
| 2021 | 7 |
| 2022 | 5 |
| 2023 | 5 |
| 2024 | 9 |
| 2025 | 5 |
| 2026 | 2 |

## Year Filter Validation (v0.3.3)

- **Requested year range**: 2015 – 2026
- **Actual year range**: 2015 – 2026
- **Out-of-range records count**: 0
- **Out-of-range file**: 03_metadata_cleaned/out_of_range_records.xlsx
- **Year filter status**: **PASS**

## Validity Checks

- **empty_title**: 0
- **short_title_under_10_chars**: 0
- **all_caps_titles**: 6
- **placeholder_abstracts_under_50_chars**: 1
- **email_in_author_field**: 0
- **non_numeric_citation_count**: 0

## Language Distribution

- **en**: 69

## Document Type Distribution

- **Journal Article**: 68
- **review**: 1

## Source Distribution

- **Crossref**: 59
- **OpenAlex**: 10

## Issue Summary

- **records_missing_abstract**: 44
- **records_short_abstract**: 1
- **records_missing_authors**: 3
