# 08 — v0.7.2 Methods & Introduction Readiness Report

**Date**: 2026-06-28
**Project**: 工业设计视角下的可持续设计
**Version**: v0.7.2 — Methods and Introduction Drafting Under Evidence Constraints

---

## 1. Deliverables Checklist

| # | Deliverable | Status |
|---|-------------|--------|
| 1 | English Introduction draft | **GENERATED** — 01_introduction_draft_en.md (~1,450 words) |
| 2 | Chinese Introduction draft | **GENERATED** — 02_introduction_draft_cn.md (~2,200字) |
| 3 | English Methods draft | **GENERATED** — 03_methods_draft_en.md (~1,650 words) |
| 4 | Chinese Methods draft | **GENERATED** — 04_methods_draft_cn.md (~2,650字) |
| 5 | Introduction claim audit | **GENERATED** — 05_intro_claim_audit.xlsx (16 rows) |
| 6 | Methods factual audit | **GENERATED** — 06_methods_factual_audit.xlsx (20 rows) |
| 7 | Risky wording check | **GENERATED** — 07_risky_wording_check.md |
| 8 | Readiness report | **GENERATED** — This file |

---

## 2. Evidence Boundary Integrity

| Check | Intro EN | Intro CN | Methods EN | Methods CN | Status |
|-------|----------|----------|------------|------------|--------|
| "Not a full-text systematic review" stated | §1.5 | §1.5 | §2.1 | §2.1 | PASS |
| core_evidence = 0 stated | §1.5 | §1.5 | §2.1 | §2.1 | PASS |
| full_text_read = 0 stated | §1.5 | §1.5 | §2.1 | §2.1 | PASS |
| 129 claims all abstract_only | §1.5 | §1.5 | §2.4-2.5 | §2.4-2.5 | PASS |
| 44 readable abstracts specified | §1.1, §1.5 | §1.1, §1.5 | §2.3 | §2.3 | PASS |
| 6 metadata_only excluded from substantive | §1.5 | §1.5 | §2.3 | §2.3 | PASS |
| OpenAlex recovery 0.55-0.80 confidence | — | — | §2.4 | §2.4 | PASS |
| Conclusion level: indicative mapping | §1.5, §1.7 | §1.5, §1.7 | §2.1, §2.6 | §2.1, §2.6 | PASS |
| No paywall bypass stated | — | — | §2.1 | §2.1 | PASS |
| No Sci-Hub used stated | — | — | §2.1 | §2.1 | PASS |

---

## 3. Argument Alignment

| Check | Status |
|-------|--------|
| Article positioned as diagnostic scoping review, not synthesis review | PASS — Title and §1.5 make this unambiguous |
| Core argument (ID lens under-specified) established in Introduction | PASS — §1.2-1.4 develop the argument progressively |
| 4 diagnostic RQs presented in §1.6 | PASS — Progressive logic: map → structure → diagnose → agenda |
| 3 contributions (diagnostic, mapping, agenda-setting) in §1.7 | PASS — Each tagged with evidence basis |
| Evidence constraints stated BEFORE research questions | PASS — §1.5 precedes §1.6 |
| Falsifiability acknowledged | PASS — §1.7: "future research may confirm, revise, or overturn" |

---

## 4. Risky Wording Scan Results

| Metric | Count |
|--------|-------|
| Prohibited words found (EN drafts) | **0** |
| Prohibited words found (CN drafts) | **0** |
| Borderline words requiring attention | **2 EN + 2 CN** |
| Fixes applied | **4/4 applied** |
| Remaining unaddressed borderlines | **0** |

**Fixes applied**:
- EN §1.7: "the first" → "To our knowledge, the first"
- EN §1.7: "revealing" → "indicating"
- CN §1.7: "本文首次" → "据我们所知，本文首次"
- CN §1.1: "显著的主题扩展" → "实质性的主题扩展"

---

## 5. Factual Accuracy

| Check | Source File | Verified? |
|-------|-------------|-----------|
| 50 records | final_50_literature_cards.xlsx (50 rows) | PASS |
| 44 readable (18 original + 26 recovered) | _repair_status column | PASS |
| 6 metadata_only | _repair_status column | PASS |
| 129 claims (67 + 62) | final_50_claim_index.xlsx + v0.6.1 audit | PASS |
| All 129 = abstract_only | evidence_level column | PASS |
| 30 journals | 06_journal_source_matrix.xlsx | PASS |
| 2015-2026 year range | year column in literature_cards | PASS |
| OpenAlex recovery confidence 0.55-0.80 | recovery_confidence column (recovered only) | PASS |
| 20 synthesized claims | 07_evidence_weighted_claim_matrix.xlsx | PASS |
| 8 themes, 12 strategies, 10 method types, 12 frameworks, 8 gaps | Matrices 01-08 | PASS |

---

## 6. Introduction Structure Check

| § | Content | Present? | Evidence-bounded? |
|---|---------|----------|-------------------|
| 1.1 | Sustainable design as expanding but fragmented field | Yes | Yes — "across the 44 publications with readable abstracts" |
| 1.2 | Problem of disciplinary dispersion | Yes | Yes — attributes to SC15, uses "appears to be" |
| 1.3 | Why industrial design lens matters (3 examples) | Yes | Yes — "do not prove...they indicate" |
| 1.4 | Knowledge gap (under-specified lens) | Yes | Yes — "does not claim that no ID research exists" |
| 1.5 | This study (method, evidence boundary) | Yes | Yes — prominent evidence boundary paragraph |
| 1.6 | Research questions (4 diagnostic RQs) | Yes | N/A (research design) |
| 1.7 | Contributions (3-layer) | Yes | Yes — "offered at the level of indicative mapping" |
| 1.8 | Article structure | Yes | N/A (roadmap) |

---

## 7. Methods Structure Check

| § | Content | Present? | Factually accurate? |
|---|---------|----------|---------------------|
| 2.1 | Review design and evidence boundary | Yes | Yes — numbers verified against audit |
| 2.2 | Data sources and search strategy | Yes | Yes — Scopus/WoS, exclusion criteria, Crossref strategy |
| 2.3 | Screening and pool construction | Yes | Yes — composition breakdown, journal list |
| 2.4 | Abstract recovery and evidence grading | Yes | Yes — OpenAlex inverted index, 3-tier grading |
| 2.5 | AI-assisted reading and validation | Yes | Yes — 3-stage validation, v0.6.1 audit |
| 2.6 | Synthesis matrix construction | Yes | Yes — 9 matrices, 20 SC claims, writing-usable criteria |

---

## 8. Cross-Draft Consistency

| Element | EN Intro | CN Intro | EN Methods | CN Methods | Consistent? |
|---------|----------|----------|------------|------------|-------------|
| 50 records | §1.5 | §1.5 | §2.3 | §2.3 | PASS |
| 44 readable abstracts | §1.1, §1.5 | §1.1, §1.5 | §2.3 | §2.3 | PASS |
| 18 original + 26 recovered | §1.5 | §1.5 | §2.3, §2.4 | §2.3, §2.4 | PASS |
| 6 metadata_only | §1.5 | §1.5 | §2.3 | §2.3 | PASS |
| 129 claims | §1.5 | §1.5 | §2.5 | §2.5 | PASS |
| 0 full_text, 0 core_evidence | §1.5 | §1.5 | §2.1 | §2.1 | PASS |
| 30 journals | — | — | §2.3 | §2.3 | PASS (Methods only) |
| 8 themes | §1.1 | §1.1 | §2.6 | §2.6 | PASS |
| 4 RQs | §1.6 | §1.6 | — | — | PASS (Intro only) |
| 3 contributions | §1.7 | §1.7 | — | — | PASS (Intro only) |

---

## 9. What Is Ready for Next Step

The following can be drafted immediately after this report:

| Section | Evidence Source | Key Claims | Readiness |
|---------|----------------|------------|-----------|
| **§3 Results I: Knowledge Landscape** | 01_theme_synthesis_matrix, 02_method_synthesis_matrix, 05_temporal_evolution_matrix | SC01, SC02, SC06, SC07, SC08, SC10, SC11, SC12, SC14, SC17, SC19 (all Tier 1-2) | READY |
| **§4 Results II: ID Perspective — Presence or Absence?** | 07_evidence_weighted_claim_matrix (SC03, SC04, SC09, SC15, SC20) | 5 strongest diagnostic claims | READY |
| **§5 Results III: Eight Gaps as Research Agenda** | 08_research_gap_matrix (G01-G08) | All 8 gaps | READY |

---

## 10. Decision

**READY_FOR_THEME_SYNTHESIS_DRAFTING**

All v0.7.2 criteria met:

1. English Introduction generated (~1,450 words)
2. Chinese Introduction generated (~2,200字)
3. English Methods generated (~1,650 words)
4. Chinese Methods generated (~2,650字)
5. Introduction claim audit completed (16 claims audited, all can_state=True)
6. Methods factual audit completed (20 statements audited, all can_state=True)
7. Risky wording check completed (0 prohibited words, 4 borderline fixes applied)
8. Evidence boundary preserved across all 4 drafts
9. All numbers cross-verified against source data files
10. v0.6.1 matrices and v0.7.1 reframing outputs preserved

**Next step**: Draft Results I (§3) — The Knowledge Landscape — using the 8 themes, 10 method types, 12 frameworks, and 4 temporal periods mapped in the synthesis matrices.

---

## 11. Post-v0.7.2 Action Items

1. [ ] Draft Results I (§3): Knowledge landscape — thematic mapping
2. [ ] Draft Results II (§4): ID perspective — presence or absence
3. [ ] Draft Results III (§5): Eight gaps as research agenda
4. [ ] Draft Discussion (§6): Why is the designer missing?
5. [ ] Draft Conclusion (§7): A research agenda, not a verdict
6. [ ] Write title and abstract after body drafting is complete
7. [ ] Prepare PRISMA-ScR checklist as supplementary material
8. [ ] Select target journal and adjust tone accordingly

---

*Generated by Design Review Workflow v0.7.2*
*2026-06-28*
