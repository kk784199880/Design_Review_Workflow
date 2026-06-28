# Data Quality Audit Report

**Version**: v0.3.3
**Timestamp**: 2026-06-28T14:09:13.801055
**Total Records**: 200
**Overall Quality Score**: B

## Field Completeness

| Field | Filled | Missing | Fill Rate |
|-------|--------|---------|----------|
| title | 200 | 0 | 100.0% |
| authors | 196 | 4 | 98.0% |
| year | 200 | 0 | 100.0% |
| journal | 193 | 7 | 96.5% |
| abstract | 144 | 56 | 72.0% |
| keywords | 100 | 100 | 50.0% |
| doi | 200 | 0 | 100.0% |
| url | 200 | 0 | 100.0% |
| source_database | 200 | 0 | 100.0% |
| citation_count | 134 | 66 | 67.0% |
| open_access_status | 200 | 0 | 100.0% |
| pdf_url | 163 | 37 | 81.5% |
| document_type | 200 | 0 | 100.0% |
| language | 200 | 0 | 100.0% |
| Relevance_Level | 200 | 0 | 100.0% |
| Review_Theme | 200 | 0 | 100.0% |
| Research_Method | 200 | 0 | 100.0% |
| Theory_Framework | 200 | 0 | 100.0% |
| Classification_Confidence | 200 | 0 | 100.0% |

## DOI Quality

- **Valid**: 200
- **Invalid**: 0
- **Missing**: 0
- **Valid rate**: 100.0%

## Year Distribution

- **Range**: 2015 – 2026
- **Missing**: 0
- **Out of range**: 0

| Year | Count |
|------|-------|
| 2015 | 4 |
| 2016 | 4 |
| 2017 | 1 |
| 2018 | 7 |
| 2019 | 7 |
| 2020 | 5 |
| 2021 | 7 |
| 2022 | 11 |
| 2023 | 34 |
| 2024 | 46 |
| 2025 | 37 |
| 2026 | 37 |

## Year Filter Validation (v0.3.3)

- **Requested year range**: 2015 – 2026
- **Actual year range**: 2015 – 2026
- **Out-of-range records count**: 0
- **Out-of-range file**: 03_metadata_cleaned/out_of_range_records.xlsx
- **Year filter status**: **PASS**

## Validity Checks

- **empty_title**: 0
- **short_title_under_10_chars**: 0
- **all_caps_titles**: 2
- **placeholder_abstracts_under_50_chars**: 0
- **email_in_author_field**: 0
- **non_numeric_citation_count**: 0

## Language Distribution

- **en**: 199
- **tr**: 1

## Document Type Distribution

- **Journal Article**: 178
- **review**: 17
- **preprint**: 3
- **Book**: 1
- **Book Chapter**: 1

## Source Distribution

- **OpenAlex**: 100
- **Crossref**: 100

## Issue Summary

- **records_missing_abstract**: 56
- **records_missing_authors**: 4
