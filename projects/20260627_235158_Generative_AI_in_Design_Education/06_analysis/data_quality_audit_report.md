# Data Quality Audit Report

**Version**: v0.3.3
**Timestamp**: 2026-06-27T23:54:32.399391
**Total Records**: 200
**Overall Quality Score**: B

## Field Completeness

| Field | Filled | Missing | Fill Rate |
|-------|--------|---------|----------|
| title | 200 | 0 | 100.0% |
| authors | 196 | 4 | 98.0% |
| year | 200 | 0 | 100.0% |
| journal | 193 | 7 | 96.5% |
| abstract | 140 | 60 | 70.0% |
| keywords | 100 | 100 | 50.0% |
| doi | 200 | 0 | 100.0% |
| url | 200 | 0 | 100.0% |
| source_database | 200 | 0 | 100.0% |
| citation_count | 156 | 44 | 78.0% |
| open_access_status | 200 | 0 | 100.0% |
| pdf_url | 157 | 43 | 78.5% |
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
| 2015 | 14 |
| 2016 | 7 |
| 2017 | 7 |
| 2018 | 12 |
| 2019 | 12 |
| 2020 | 9 |
| 2021 | 12 |
| 2022 | 15 |
| 2023 | 34 |
| 2024 | 37 |
| 2025 | 21 |
| 2026 | 20 |

## Year Filter Validation (v0.3.3)

- **Requested year range**: 2015 – 2026
- **Actual year range**: 2015 – 2026
- **Out-of-range records count**: 0
- **Out-of-range file**: projects\20260627_235158_Generative_AI_in_Design_Education\03_metadata_cleaned\out_of_range_records.xlsx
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
- **ng**: 1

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

- **records_missing_abstract**: 60
- **records_missing_authors**: 4
