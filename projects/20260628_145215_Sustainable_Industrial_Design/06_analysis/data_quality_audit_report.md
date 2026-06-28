# Data Quality Audit Report

**Version**: v0.3.3
**Timestamp**: 2026-06-28T14:53:57.652037
**Total Records**: 20
**Overall Quality Score**: B

## Field Completeness

| Field | Filled | Missing | Fill Rate |
|-------|--------|---------|----------|
| title | 20 | 0 | 100.0% |
| authors | 20 | 0 | 100.0% |
| year | 20 | 0 | 100.0% |
| journal | 20 | 0 | 100.0% |
| abstract | 9 | 11 | 45.0% |
| keywords | 10 | 10 | 50.0% |
| doi | 20 | 0 | 100.0% |
| url | 20 | 0 | 100.0% |
| source_database | 20 | 0 | 100.0% |
| citation_count | 19 | 1 | 95.0% |
| open_access_status | 20 | 0 | 100.0% |
| pdf_url | 20 | 0 | 100.0% |
| document_type | 20 | 0 | 100.0% |
| language | 20 | 0 | 100.0% |
| Relevance_Level | 20 | 0 | 100.0% |
| Review_Theme | 20 | 0 | 100.0% |
| Research_Method | 20 | 0 | 100.0% |
| Theory_Framework | 20 | 0 | 100.0% |
| Classification_Confidence | 20 | 0 | 100.0% |

## DOI Quality

- **Valid**: 20
- **Invalid**: 0
- **Missing**: 0
- **Valid rate**: 100.0%

## Year Distribution

- **Range**: 2015 – 2024
- **Missing**: 0
- **Out of range**: 0

| Year | Count |
|------|-------|
| 2015 | 1 |
| 2016 | 4 |
| 2017 | 3 |
| 2018 | 3 |
| 2019 | 1 |
| 2020 | 1 |
| 2021 | 2 |
| 2022 | 1 |
| 2023 | 1 |
| 2024 | 3 |

## Year Filter Validation (v0.3.3)

- **Requested year range**: 2015 – 2026
- **Actual year range**: 2015 – 2024
- **Out-of-range records count**: 0
- **Out-of-range file**: 03_metadata_cleaned/out_of_range_records.xlsx
- **Year filter status**: **PASS**

## Validity Checks

- **empty_title**: 0
- **short_title_under_10_chars**: 0
- **all_caps_titles**: 1
- **placeholder_abstracts_under_50_chars**: 0
- **email_in_author_field**: 0
- **non_numeric_citation_count**: 0

## Language Distribution

- **en**: 20

## Document Type Distribution

- **Journal Article**: 16
- **review**: 4

## Source Distribution

- **OpenAlex**: 10
- **Crossref**: 10

## Issue Summary

- **records_missing_abstract**: 11
