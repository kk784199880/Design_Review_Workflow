# Methods Section Blueprint — v0.7.0

**生成日期**: 2026-06-28 22:37:27

---

## 1. Review Type

**AI-assisted scoping review** (NOT a full-text systematic review).

Key characteristics:
- Based on bibliographic metadata, abstracts, and openly accessible links
- No local full-text PDFs accessed
- No Sci-Hub, no paywall bypass, no simulated login
- All legal OA information retrieval only
- Abstract recovery via open APIs (OpenAlex)

## 2. Data Sources

- Scopus
- Web of Science
- Search period: 2015-2026
- Language: English only
- Target: intersection of "sustainable design" × "industrial design" / "product design"

## 3. Search Strategy

- Initial retrieval: keyword-based search across title, abstract, keywords
- 5-level conservative deduplication pipeline
  - Level 1: DOI exact match
  - Level 2: Title fuzzy match (>90% similarity)
  - Level 3: Author + Year + Journal match
  - Level 4: Abstract fragment match
  - Level 5: Manual review of borderline cases
- Screening by relevance: Relevance_Level (high/medium/low) based on title + abstract review

## 4. Inclusion / Exclusion Logic

**Included**:
- English-language journal articles, conference proceedings, book chapters
- Content addressing sustainable design in product/industrial design contexts
- Years 2015-2026

**Excluded**:
- Non-English publications
- Pure engineering LCA studies without design process discussion
- Pure material science without design application
- Duplicate records (via 5-level dedup)

## 5. Evidence Grading

Three-tier system:

| Level | Records | Claims | Source | Use |
|-------|---------|--------|--------|-----|
| original_abstract | 18 | 67 | Direct retrieval (adequate abstracts) | Substantive arguments |
| recovered_abstract | 26 | 62 | OpenAlex inverted index (confidence 0.55-0.80) | Substantive arguments with caution |
| metadata_only | 6 | 0 | Abstract unrecoverable from all 3 APIs | Trend statistics ONLY |

## 6. Abstract Recovery via OpenAlex

- API: `https://api.openalex.org/works/doi:{DOI}`
- Method: Decode `abstract_inverted_index` field (word → position array)
- Recovery rate: 26/32 (81.2%)
- 6 unrecoverable: LIT-03-05, LIT-04-03, LIT-05-05, LIT-06-02, LIT-07-05, LIT-08-05
- Cascade: Crossref → OpenAlex → Semantic Scholar (all free, legal, no auth)
- Crossref returned 0 abstracts; OpenAlex was sole recovery source
- Recovery confidence: 0.80 (full-length, >300 chars), 0.55 (short/truncated, 50-299 chars)
- Known risk: inverted index decoding may produce minor formatting artifacts

## 7. AI-Assisted Reading Protocol

- **v0.5.2** (original 50 records): AI reading with reading_level determined by abstract availability
  - 17 records: `full_text_url_available__downgraded_to_abstract` (OA URLs found but only abstract used)
  - 1 record: `abstract_only`
  - 32 records: `metadata_only` (abstract too short/unavailable)
- **v0.5.3** (abstract recovery): OpenAlex API recovery for 32 metadata_only records
- **v0.5.4** (incremental repair reading): 6 AI reading batches for 26 recovered abstracts
  - All 62 repair claims: `evidence_level = abstract_only`
  - `recovery_source` and `recovery_confidence` preserved on every claim
- **v0.6.0/v0.6.1** (synthesis): Claim merge, DOI-based matching, synthesis matrix construction

## 8. Validation Checks

1. JSON format validation for all 6 repair batch outputs
2. literature_id coverage check
3. Evidence level audit: 0 full_text_read claims
4. recovery_source and recovery_confidence preservation
5. DOI matching between repair records and pool records
6. Claim merge audit: 67 original + 62 repair = 129 claims verified
7. No invented DOI/author/year/journal
8. All claims have literature_id, evidence_level, confidence, needs_manual_check

## 9. Claim Merge Audit (v0.6.1)

- v0.6.0 bug: only repair claims (62) were used, losing original 67 claims
- Fix: DOI-based matching, correct merge of v0.5.2 + v0.5.4 claims
- Result: 129 substantive claims (67 original + 62 repair)
- Deduplication: 0 duplicate claim_ids
- Evidence discipline maintained: 0 full_text_read, 0 core_evidence

## 10. Limitations of Abstract-Level Synthesis

1. **No local full-text PDFs**: All analysis based on abstracts
2. **OpenAlex recovery uncertainty**: 26 abstracts recovered from inverted index, confidence 0.55-0.80
3. **6 metadata-only records**: Excluded from substantive argument
4. **AI-reading verification**: All AI-generated claims validated through JSON checks but benefit from human spot-checking
5. **Database scope**: Scopus/WoS only; grey literature, non-English, and non-indexed journals excluded
6. **Conclusion level**: Mapping/scoping/indicative synthesis; NOT causal or confirmatory

### Recommended Wording for Methods Section

> "This study is an AI-assisted scoping review based on bibliographic metadata,
> abstracts, and openly accessible links. It is not a full-text systematic
> review. No local full-text PDFs were accessed. All substantive claims used
> in this review derive from original abstracts retrieved during the initial
> search (n = 18 records, 67 claims) or abstracts recovered from the OpenAlex
> API inverted index (n = 26 records, 62 claims, recovery confidence 0.55-0.80).
> Six records remained unrecoverable and were excluded from substantive
> argument, used only for trend statistics. The evidence base contains 0
> full-text records and 0 core evidence claims. Conclusions are presented
> as indicative synthesis at the scoping/mapping level."

---
*Generated by Design Review Workflow v0.7.0*
*2026-06-28 22:37:27*
