# Writing Prompt Pack — v0.7.0

**Generated**: 2026-06-28 22:37:27
**Purpose**: Section-by-section writing prompts for drafting the review paper.
**CRITICAL**: All prompts enforce evidence boundaries — no invented references, no full-text claims, hedging language required.

---

## 1. Introduction Writing Prompts

### Prompt 1.1 — Background

```
Write the background section for a scoping review titled "From Eco-design to
Circular Product Design: An AI-Assisted Scoping Review of Sustainable Design
Research in Industrial Design".

Evidence available:
- SC01: DfS evolved from product-centric to system-level (Ceschin & Gaziulusoy 2016)
- SC14: Sustainable design research is fragmented across domains

Writing rules:
- Use hedging: "based on the abstract," "appears to," "suggests"
- Do NOT claim "the literature proves" or "it is well established that"
- State clearly: "This is an abstract-level scoping review, not a full-text systematic review"
- Mention that the review covers 50 records (44 readable abstracts, 6 metadata-only)
```

### Prompt 1.2 — Problem Statement

```
Write the problem statement for the scoping review. The core argument:
industrial design perspective is under-specified in sustainable design
research compared to engineering, management, and environmental science.

Evidence: SC15 (medium evidence strength, cross-cutting synthesis).

Rules:
- Use "indicates," "points to," "can be interpreted as"
- Do NOT cite specific statistics that weren't verified from full text
- The problem is about perspective absence, not about technical errors in existing research
```

### Prompt 1.3 — Research Questions

```
Write the research objectives for the scoping review. Three questions:
1. What is the thematic structure of sustainable design research from an industrial design perspective?
2. How are methods, frameworks, and design strategies distributed and evolving?
3. What are the key research gaps from an industrial design perspective?

Rules: Keep as scoping/review questions, not hypothesis-testing questions.
```

---

## 2. Methods Writing Prompts

### Prompt 2.1-2.5 — Methods Section

```
Write the complete methods section for an AI-assisted scoping review.

MUST INCLUDE:
- Review type: AI-assisted scoping review (NOT full-text systematic review)
- Data sources: Scopus and Web of Science
- Records: 50 total → 44 readable abstracts + 6 metadata-only
- Evidence grading: original_abstract (67 claims), recovered_abstract (62 claims), metadata_only (0 substantive claims)
- Abstract recovery: OpenAlex API inverted index (26 recovered, 6 unrecoverable)
- AI reading: 6 repair batches, JSON validation, claim merge audit
- Evidence boundary: 0 full_text_read, 0 core_evidence, all abstract_only

MUST STATE:
"The present study is NOT a full-text systematic review. No local PDF full texts
were accessed. All substantive claims derive from original or recovered abstracts.
Conclusions remain at the mapping/scoping/indicative synthesis level."
```

---

## 3. Theme Synthesis Writing Prompts

### Prompt 3.1-3.8 — Thematic Structure

```
Write the thematic synthesis section covering 8 themes (T01-T08).

For EACH theme:
1. State how many papers were identified
2. State the evidence basis (original_abstract vs recovered_abstract distribution)
3. State the confidence level (medium / low-to-medium / low)
4. Use available synthesized claims with their claim IDs
5. Explicitly note when evidence is thin (e.g., T06 with only 2 papers)

CRITICAL RULES:
- Use ONLY claims listed in section_claim_mapping
- Prefix substantive statements with "Based on the abstracts reviewed," or "The abstract of [Author] suggests that"
- For themes with only recovered abstracts: add "[via recovered abstract]" qualifier
- For T06 (Design Education): explicitly flag as "severely limited evidence base"
- Never write "the full paper demonstrates" — all evidence is abstract-level
```

---

## 4. Method/Framework Synthesis Writing Prompts

### Prompt 4.1-4.4 — Methods and Evolution

```
Write the methods, frameworks, and evolution synthesis section.

Data: 10 method categories, 12 frameworks, 12 strategies, 4 temporal periods.

Rules:
- Present as descriptive mapping, not causal analysis
- Use "the most frequently observed method in the abstracts was..."
- For temporal evolution: "the abstracts suggest a shift from X to Y"
- Frame strategies as "identified in the reviewed abstracts" not "proven effective"

Available claims: SC01, SC02, SC06, SC07, SC10, SC11, SC14
```

---

## 5. Discussion Writing Prompts

### Prompt 5.1-5.4 — Discussion

```
Write the discussion section synthesizing the knowledge shift from eco-design
to circular product design.

Four discussion threads:
1. From environmental impact reduction to lifecycle value organization
2. From single-product optimization to systemic PSS design
3. From engineering assessment tools to design practice translation
4. Uniqueness and deficiency of the industrial design perspective

CRITICAL RULES:
- Frame as "indicative synthesis" not "conclusive findings"
- Hedging: "tentatively suggests," "may indicate," "can be read as"
- Specifically note: "These interpretations are based on abstract-level evidence and require full-text validation"
- For each thread, state the evidence strength (medium/low-to-medium/low)
```

---

## 6. Research Gaps Writing Prompts

### Prompt 6.1-6.5 — Research Gaps

```
Write the research gaps section covering 8 gaps (G01-G08).

For each gap:
1. Define the gap clearly
2. State the evidence strength
3. Link to supporting claims
4. Propose future direction

Priority gaps to emphasize:
- G03 (UX in circular design): strongest single-gap finding (medium evidence)
- G06 (Design education): critical for building future capacity
- G02 (Industrial design perspective): core argument of the review

Rules:
- "The reviewed abstracts reveal a gap in..." not "There is a gap in the literature"
- Do NOT claim the review is comprehensive enough to declare definitive gaps
- Frame as "areas warranting further investigation based on the current abstract-level mapping"
```

---

## 7. Conclusion Writing Prompts

### Prompt 7.1-7.4 — Conclusion

```
Write the conclusion section.

Must include:
1. Main findings (8 themes, 12 strategies, 12 frameworks, 8 gaps)
2. Theoretical and practical implications
3. Limitations (detailed — see limitations_statement)
4. Future research directions

CRITICAL RULES:
- Open with: "This AI-assisted scoping review, based on 44 readable abstracts..."
- For main findings: "The abstracts suggest..." "The evidence points to..."
- Limitations paragraph must be substantial (not a single sentence)
- Do NOT end with strong claims — end with "These findings, while preliminary due to their abstract-level basis, provide..."
- The final sentence should reinforce the scoping review's mapping function
```

---

## UNIVERSAL WRITING RULES (apply to ALL prompts above)

### Evidence Language Requirements

| AVOID | USE INSTEAD |
|-------|-------------|
| "the literature shows" | "the reviewed abstracts suggest" |
| "it is well established" | "based on the abstracts examined" |
| "research has proven" | "the abstracts indicate / point to" |
| "strong evidence" | "medium / low-to-medium evidence from abstracts" |
| "the full papers demonstrate" | "the abstracts describe / report" |
| "comprehensive review" | "AI-assisted scoping review" |
| "systematic review" | "scoping review (abstract-level)" |

### Mandatory Hedging Phrases

English:
- suggests, indicates, points to, appears to, can be interpreted as
- based on the abstract, according to the abstract
- tentatively, preliminarily
- at the abstract level, within the limits of abstract-level evidence

Chinese:
- 根据摘要级证据显示 (based on abstract-level evidence)
- 初步表明 (preliminarily indicates)
- 可被理解为 (can be interpreted as)
- 在摘要级证据范围内 (within the limits of abstract-level evidence)
- 暗示/指向 (suggests/points to)

### Prohibited Actions

1. NEVER invent reference details not in the evidence index
2. NEVER add papers outside the 50-record pool
3. NEVER claim full-text was read
4. NEVER write causal conclusions ("X causes Y," "X leads to Y")
5. NEVER claim statistical significance without verifying from source
6. NEVER upgrade abstract_only evidence to sound like full-text evidence
7. NEVER remove or weaken the limitations statement
8. NEVER present synthesized claims (SC01-SC20) as direct quotations from papers

---
*Generated by Design Review Workflow v0.7.0*
*2026-06-28 22:37:27*
