# Sustainable Industrial Design — Search Strategy v0.4.8

**Topic**: 工业设计视角下的可持续设计 (Sustainable Design from an Industrial Design Perspective)
**Date**: 2026-06-28
**Preset**: `config/presets/sustainable_industrial_design.yaml`

---

## 1. Problem Statement

The 10-record trial (v0.4.7) revealed a critical source asymmetry:

| Source | Precision | Issue |
|--------|-----------|-------|
| **Crossref** | 100% (10/10) | Relevance-sorted, indexes design journals well |
| **OpenAlex** | 10% (1/10) | Citation-sort buries low-citation design papers under high-citation adjacent-field papers |
| **Semantic Scholar** | N/A | 429 rate-limited without API key |

**Root cause**: OpenAlex defaults to `cited_by_count:desc`. When a query contains broad terms like "product" or "design", highly-cited papers from medicine (ESC Guidelines: 3200+ cites), materials science (Lithium-Ion Batteries), and nutrition (NOVA food classification) dominate results — even when they have zero connection to industrial design.

**Solution**: AND-structured queries + relevance sort + strict post-fetch topic filtering.

---

## 2. Keyword Architecture

### 2.1 Three-Group Structure

```
Query = (Group A) AND (Group B OR Group C)
```

**Group A — Industrial / Product Design** (AND-mandatory):
These terms anchor every result to the design discipline. Without an A-term match, the paper is excluded.

- `"industrial design"` — core discipline identifier
- `"product design"` — broader, captures more results
- `"product development"` — adjacent but design-adjacent
- `"design engineering"` — engineering design interface
- `"design research"` — design methodology
- `"product redesign"` — specific design activity
- `"design process"` — design methodology

**Group B — Sustainable Design** (OR with Group C):
- `"sustainable design"` — direct match
- `"sustainable product design"` — compound term
- `"design for sustainability"` (DfS) — established methodology
- `"eco-design"` / `"ecodesign"` — EU/Asian terminology
- `"life cycle design"` / `"lifecycle design"` — LCD methodology
- `"life cycle assessment"` / `"LCA"` — assessment method
- `"design for environment"` (DfE) — established methodology
- `"green design"` — broader term

**Group C — Circular Design** (OR with Group B):
- `"circular design"` — direct match
- `"circular product design"` — compound term
- `"circular economy"` — broader context (used carefully)
- `"design for circular economy"` — methodology
- `"product-service system"` / `"PSS design"` — PSS methodology
- `"design for disassembly"` — DfD
- `"design for repair"` / `"repairability"` — right-to-repair
- `"durability"` / `"design for longevity"` — product lifetime
- `"material circularity"` — materials strategy
- `"design for remanufacturing"` — DfRem

### 2.2 Why AND-Structured?

OpenAlex's default sort is `cited_by_count:desc`. An OR-only query like:

```
"sustainable" OR "product design" OR "eco-design" OR "circular economy"
```

...matches single keywords in highly-cited papers from any discipline. The result: 9/10 medical papers in the first trial run.

The AND structure forces every result to contain BOTH a design-anchor term AND a sustainability/circular term. This eliminates the citation-sort pollution because a paper about "ESC Guidelines" (cardiology, 3200 cites) won't contain "industrial design" or "product design".

### 2.3 Exclusion Keywords (Strict Filter)

Applied post-retrieval. Papers matching exclusion keywords are removed if they lack compensating design-context keywords.

**architecture_urban** (13 terms): architecture, urban planning, urban design, landscape, building design, construction, city planning, regional planning, civil engineering, environmental engineering, green building, smart city, public space, urban development, housing

**medical_clinical** (15 terms): food, nutrition, clinical, patient, medical, healthcare, disease, dementia, oxidative stress, pharmaceutical, drug, hospital, therapy, surgery, diagnosis

**energy_materials_pure** (14 terms): lithium-ion battery, battery chemistry, battery electrode, ammonia synthesis, hydrogen fuel cell, electrocatalysis, photocatalysis, water treatment, wastewater, agriculture, crop, soil, concrete, cement, steel manufacturing

---

## 3. Database-Specific Strategies

### 3.1 OpenAlex

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `sort` | `relevance` | NOT citation count — avoids adjacent-field pollution |
| Query structure | AND | Forces design+sustainability co-occurrence |
| `max_results` | 25 | Reduced from 50; OpenAlex precision is ~10% for this topic |
| Post-fetch filter | **Yes** | Strict topic filter applied after retrieval |
| `filter` | `publication_year:2015-2026` | Year range |
| `per_page` | 25 | Single page |

**Post-fetch topic filter rules**:
1. Title or abstract MUST contain ≥1 design keyword: industrial design, product design, eco-design, circular product design, design for sustainability, lifecycle design, ecodesign
2. If title has zero design keywords → demote to manual_review_pool or exclude
3. If journal is medical/clinical/chemistry/agriculture → automatic exclude

### 3.2 Crossref

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `sort` | `relevance` | Crossref relevance ranking handles design topics well |
| Query structure | OR | Crossref relevance sort naturally surfaces design papers |
| `max_results` | 60 | Primary source — 100% precision in 10-record trial |
| Post-fetch filter | No | Already high precision |
| `filter` | `type:journal-article` | Only journal articles |

Crossref indexes design-specific journals well:
- Design Studies (SSCI)
- The Design Journal (AHCI)
- Journal of Engineering Design (SCIE)
- Archives of Design Research
- Proceedings of the Design Society
- International Design Journal

### 3.3 Semantic Scholar

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `sort` | `relevance` | Default |
| Query structure | Phrase | Focused phrase queries |
| `max_results` | 15 | Conservative; may be 429 rate-limited |
| Post-fetch filter | Yes | Quality safety net |
| Fallback on 429 | `skip_and_record` | Do NOT retry or use sample data |

Semantic Scholar requires an API key for reliable access. Without one, it frequently returns 429. The trial records 0 from this source when rate-limited — never backfills with sample data.

---

## 4. Source Allocation

```
Crossref:   60 records  (60%) — primary, high precision
OpenAlex:   25 records  (25%) — secondary, post-filtered
S2:         15 records  (15%) — supplementary, API-key dependent
─────────────────────────────────
Total:     100 records (target before dedup)
```

**Rationale**: Crossref's 100% precision in the 10-record trial makes it the primary source. OpenAlex contributes diversity but needs aggressive filtering. Semantic Scholar is supplementary and may return 0.

---

## 5. Relevance Scoring (v0.4.8 Tuned)

### 5.1 High Relevance
1. **Title contains design+sustainability**: product design / industrial design / eco-design / ecodesign / circular product design / design for sustainability / sustainable product design / lifecycle design / life cycle design
2. **Title/abstract combo**: Both a design term AND a sustainability/circular term present
3. **Design journal + sustainability**: Published in a recognized design journal AND abstract mentions sustainability/circular/eco-design

### 5.2 Medium Relevance
1. **Broad design abstract**: Mentions product/design/sustainability but title not specific
2. **Adjacent engineering**: Engineering design, manufacturing design, product development, materials for product design
3. **PSS/durability/repair**: Related to PSS, repairability, durability, design for disassembly without clear design context

### 5.3 Low / Exclude
1. Architecture/urban (no design context)
2. Medical/clinical (no design context)
3. Pure materials/chemistry (no design context)
4. Environmental without design context
5. Sustainability without design/product/industrial design context

---

## 6. Drift Detection

Four categories monitored post-retrieval:

| Category | Action | Example Flag |
|----------|--------|-------------|
| architecture_urban | `flag_as_drift` | "building design", "smart city" |
| medical_clinical | `flag_as_drift` | "clinical trial", "patient outcomes" |
| pure_materials_energy | `flag_as_drift` | "lithium-ion battery", "electrocatalysis" |
| agriculture_water | `flag_as_drift` | "crop yield", "wastewater treatment" |
| environmental_policy_no_design | `flag_unclear` | "climate policy", "carbon tax" |

---

## 7. 100-Record Trial Success Criteria

| Criterion | Threshold | Rationale |
|-----------|-----------|-----------|
| `sample_data_count` | = 0 | All real API calls |
| `year_range` | Within 2015-2026 | No out-of-range records |
| `min_final_candidate_pool` | ≥ 50 | At least 50 papers for review |
| `min_ai_reading_pool` | ≥ 30 | At least 30 for AI reading |
| `min_high_plus_medium` | ≥ 50 | Majority relevant |
| `max_drift_rate` | ≤ 20% | No more than 20% off-topic |
| `crossref_precision` | ≥ 80% | Crossref should maintain high precision |
| `openalex_precision` | ≥ 30% | Significant improvement over 10% baseline |

### Decision Matrix

| Condition | Decision |
|-----------|----------|
| All criteria met, drift ≤ 20%, pool ≥ 50 | **PROCEED_TO_AI_READING** |
| Pool ≥ 40 but drift > 20% | **ADJUST_QUERY_FIRST** |
| Pool < 40 or sample_data > 0 | **NOT_READY** |

---

## 8. Lessons from 10-Record Trial

1. **Crossref is the anchor**: 10/10 ON_TOPIC. Its relevance ranking understands design topics and indexes design-specific journals. Allocate the majority of source weight here.

2. **OpenAlex needs AND-structure**: OR-only + citation sort = 90% adjacent-field pollution. AND-structured + relevance sort improves precision but still needs post-fetch filtering.

3. **Semantic Scholar is unreliable without API key**: 429 on both runs. Accept 0 from this source rather than degrading data quality with sample data.

4. **Exclusion keywords must be comprehensive**: The first run missed "food" and "nutrition" — a nutrition paper (NOVA food classification, 2226 cites) passed through because "product" matched "ultra-processed food products." v0.4.8 adds 15 medical/clinical exclusion terms.

5. **Relevance scorer needs topic-specific tuning**: The generic scorer returned H=0 for all 20 records because it's tuned for "Generative AI in Design Education." The v0.4.8 YAML config provides topic-specific relevance rules.

6. **"Building" is a false-positive trigger**: "Building dynamic capabilities" (business strategy) was flagged as DRIFT because "building" is in the architecture exclusion list. The drift detection should check for context, not just single-word matches.

---

*Generated by Design Review Workflow v0.4.8*
