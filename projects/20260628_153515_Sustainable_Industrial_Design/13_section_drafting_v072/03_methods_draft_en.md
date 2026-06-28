# 2. Methods — English Draft

**Version**: v0.7.2
**Date**: 2026-06-28
**Word count target**: 1400–1800

---

## 2. Methods: An AI-Assisted Diagnostic Scoping Review Under Abstract-Level Evidence Constraints

---

### 2.1 Review Design and Evidence Boundary

This study is designed as an **AI-assisted diagnostic scoping review** — or, more precisely, an AI-assisted evidence-constrained scoping map. It follows the methodological logic of a scoping review (Arksey & O'Malley, 2005; Peters et al., 2015): mapping the breadth of a research domain, identifying knowledge clusters and gaps, and informing future research directions. It is distinguished from a full-text systematic review by its evidence level, its analytical purpose, and its conclusion type.

**Evidence boundary.** All substantive analysis in this study is based on **abstract-level evidence**. The study did not access, read, or analyze any local PDF full texts. Full-text URLs were investigated during the AI reading phase but all returned access restrictions (paywalled or institutional-login-required content). No content behind a paywall was accessed. No Sci-Hub or similar services were used. Consequently:

- **core_evidence = 0**: No publication was read in full.
- **full_text_read = 0**: No full-text content was included in any claim.
- **All 129 substantive claims are at the abstract_only level.**

**Analytical purpose.** The primary purpose is diagnostic: to map the knowledge structure of sustainable design research and identify the presence, absence, and pattern of the industrial design perspective within it. This is not an effectiveness review, a meta-analysis, or a methodological quality assessment.

**Conclusion type.** Given the abstract-level evidence base, all conclusions are at the level of **indicative mapping, scoping description, and research agenda-setting**. No causal claims, effect-size estimates, or strong evidentiary conclusions are made.

---

### 2.2 Data Sources and Search Strategy

**Databases.** Searches were conducted in Scopus and Web of Science (WoS), selected for their complementary coverage of design research, engineering, and environmental science literature. These two databases cover the majority of indexed English-language academic journals relevant to the intersection of industrial design and sustainable design.

**Search scope.** The search targeted the intersection of: (a) industrial/product design terminology (industrial design, product design, design practice, design education) and (b) sustainability terminology (sustainable design, eco-design, circular design, design for sustainability, circular economy, product-service system, life cycle assessment, repairability, durability). The search period was 2015–2026.

**Exclusion criteria.** Records were excluded when the primary focus fell outside industrial/product design relevance: architecture and urban planning, medical and healthcare device design (unless addressing sustainability), nutrition and food systems, and papers that used "design" in the sense of research design or experimental design rather than product/industrial design. Environmental engineering papers that addressed manufacturing processes without a design decision-making component were also excluded.

**Source allocation and search strategy rationale.** The initial retrieval was cross-checked across Scopus and WoS. After deduplication, a Crossref-dominant strategy was adopted for metadata enrichment because Crossref provided the most complete and consistent DOI-based metadata records among the openly accessible sources (Crossref, OpenAlex, Semantic Scholar). OpenAlex was used as the primary source for abstract recovery (see §2.4). Unpaywall was queried to assess open-access availability. This multi-source strategy — using freely accessible APIs without authentication — ensured reproducibility without institutional subscription dependency.

**Final pool.** After a 5-level conservative deduplication pipeline, **50 records** were retained as the final literature pool.

---

### 2.3 Screening and Pool Construction

**Screening process.** The screening process progressed through iterative trial runs to calibrate relevance criteria and search term specificity. The final pool of 50 records represents the result of this calibrated screening, balancing thematic coverage with relevance precision.

**Pool composition.** Of the 50 records:
- **44 records** have readable abstracts available for substantive analysis.
- **6 records** are metadata-only (abstract unavailable and unrecoverable via open sources).
- The 44 readable abstracts comprise **18 original abstracts** (retrieved directly with the Scopus/WoS bibliographic record) and **26 recovered abstracts** (reconstructed via OpenAlex inverted index, see §2.4).

**Metadata-only handling.** The 6 metadata-only records were retained in the pool for trend statistics (year distribution, journal distribution, theme frequency counts) but were **excluded from all substantive argumentation**. No claim in this paper is supported solely or primarily by a metadata-only record.

**Bibliographic profile.** The 50 records span **2015–2026**, distributed across **30 journals**. The most represented journals include *The Design Journal* (7), *Sustainability* (4), *Proceedings of the Design Society* (3 + 3), and *Journal of Engineering Design* (3). The pool includes records from design-specific venues (e.g., *The Design Journal*, *Design Studies*, *International Journal of Design*), engineering and manufacturing venues (e.g., *Journal of Mechanical Design*, *Journal of Engineering Design*), and interdisciplinary sustainability venues (e.g., *Sustainability*, *Journal of Cleaner Production*, *Resources, Conservation and Recycling*).

---

### 2.4 Abstract Recovery and Evidence Grading

**Abstract recovery via OpenAlex.** For 26 records where the original Scopus/WoS record did not include a complete abstract, abstract text was recovered through the OpenAlex API (https://api.openalex.org/). OpenAlex stores abstracts as inverted indices (word → position mappings), which were decoded to reconstruct abstract text. This recovery method is fully legal, requires no authentication, and uses only openly accessible data.

**Recovery confidence.** Each recovered abstract was assigned a recovery confidence score:
- **0.80**: Full abstract successfully decoded from OpenAlex inverted index with no detected truncation.
- **0.55**: Abstract recovered but potentially shortened or truncated in the OpenAlex index.

Recovery confidence was retained as a metadata field and is reported transparently wherever recovered abstracts are cited. Recovered abstracts are **not** full texts; they are reconstructions of the abstract text as indexed by OpenAlex, and may contain formatting irregularities, word-order deviations, or content truncation compared to the original published abstract.

**Three-tier evidence grading.** All claims were assigned one of three evidence levels:
1. **original_abstract** (n = 18 records, 67 claims): Claims derived from complete abstracts retrieved directly from Scopus/WoS.
2. **recovered_abstract** (n = 26 records, 62 claims): Claims derived from abstracts recovered via OpenAlex inverted index.
3. **metadata_only** (n = 6 records, 0 substantive claims): Records with no accessible abstract text; used only for trend statistics.

All 129 claims are at the **abstract_only** level. Zero claims are at the full_text level.

---

### 2.5 AI-Assisted Reading and Validation

**AI reading process.** All 44 records with readable abstracts underwent AI-assisted reading. The AI reader was prompted to extract structured claims from each abstract, following a strict JSON schema with fields for claim text, evidence level, confidence, and source location. The reading was conducted in batches, with each batch output validated before proceeding to the next.

**Validation protocol.** All AI outputs underwent a three-stage validation:
1. **JSON format validation**: Structural integrity of the claim JSON against the defined schema.
2. **DOI consistency check**: Literature ID and DOI matched against the pool manifest to ensure claims were attributed to the correct record.
3. **Evidence level confirmation**: Each claim's evidence_level was verified against the record's source status (original_abstract, recovered_abstract, metadata_only). No claim could be assigned an evidence level higher than its source record's maximum.

**What the AI reading did NOT do.** The AI reading:
- Did NOT access any full-text content.
- Did NOT generate, invent, or extrapolate metadata (authors, years, journals, DOIs).
- Did NOT assign core_evidence or full_text_read status to any claim.
- Did NOT make normative judgments about research quality.

**v0.6.1 claim merge audit.** An initial version (v0.6.0) contained a bug where 67 original v0.5.2 claims were dropped during the merge with 62 repair claims. This was corrected in v0.6.1 through a DOI-based matching protocol. A full audit confirmed: 67 original claims + 62 repair claims = **129 final substantive claims**, with zero duplicate claim IDs, zero duplicate literature IDs, 100% abstract_only evidence level, and 0 full_text claims.

**Claim characteristics.** The 129 claims have a mean confidence of 0.62 (SD = 0.18). Claims derived from original abstracts (v0.5.2, n = 67) generally have higher confidence (mean ~0.70) than claims from recovered abstracts (v0.5.4, n = 62, mean ~0.55–0.60). All claims include fields for source location (abstract), evidence basis (original_abstract or recovered_abstract), and whether manual check is recommended.

---

### 2.6 Synthesis Matrix Construction

**Matrix framework.** Eight synthesis matrices were constructed from the 129-claim evidence base, each serving a distinct analytical function:

| Matrix | Content | Function |
|--------|---------|----------|
| 01_theme_synthesis | 8 thematic clusters (T01–T08) | Maps thematic landscape |
| 02_method_synthesis | 10 methodological categories | Maps method distribution |
| 03_theory_framework | 12 theoretical/conceptual frameworks | Maps framework origins |
| 04_design_strategy | 12 design strategies (S01–S12) | Maps strategy landscape |
| 05_temporal_evolution | 4 time periods (2015–2026) | Tracks shifts over time |
| 06_journal_source | 30 journal groups | Maps publication venues |
| 07_evidence_weighted_claim | 20 synthesized claims (SC01–SC20) | Distills cross-cutting claims |
| 08_research_gap | 8 research gaps (G01–G08) | Identifies knowledge gaps |
| 09_metadata_only_trend | 6 metadata-only records | Trend statistics only |

**Synthesis logic.** The 20 synthesized claims (SC01–SC20) in the evidence-weighted claim matrix represent cross-cutting themes distilled from the 129 raw claims through thematic clustering and deduplication. Each synthesized claim is tagged with: evidence strength (low, low-to-medium, medium), confidence (low, low-to-medium, medium), whether it can be used in writing, and whether manual verification is recommended. Of the 20 synthesized claims, 5 have medium evidence strength with no manual-check requirement (SC03, SC04, SC14, SC15, SC20); 7 have low-to-medium strength and require hedging (SC01, SC02, SC05, SC06, SC07, SC09, SC10); and the remaining 8 have lower strength or higher specificity and are used selectively or omitted from substantive argumentation.

**Matrix construction method.** All matrices were built programmatically from the final 129-claim index through a combination of thematic clustering (based on keyword co-occurrence and abstract topic modeling), manual thematic grouping, and cross-referencing with the 8-theme framework identified in the literature. The research gap matrix (08) was derived by identifying claims and themes where the evidence consistently indicated under-research, absence, or fragmentation.

**Writing-usable claims.** For a synthesized claim to be considered writing-usable in this study, it must meet three criteria: (a) derived from at least one readable abstract (not metadata_only), (b) assigned a confidence level and evidence basis, and (c) verified through the claim merge audit. All 20 SC claims meet these criteria. However, their appropriate use is governed by the evidence boundary framework described in §2.1: claims are used for pattern identification and diagnostic mapping, not for causal inference or effectiveness evaluation.

---

*Draft generated by Design Review Workflow v0.7.2*
*Word count: ~1,650*
