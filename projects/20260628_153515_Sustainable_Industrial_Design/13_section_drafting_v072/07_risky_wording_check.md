# 07 — Risky Wording Check

**Date**: 2026-06-28
**Version**: v0.7.2
**Files scanned**: 01_introduction_draft_en.md, 02_introduction_draft_cn.md, 03_methods_draft_en.md, 04_methods_draft_cn.md

---

## 1. Prohibited Words Scan — English Drafts

| Prohibited Pattern | Found in Introduction | Found in Methods | Status |
|--------------------|----------------------|-----------------|--------|
| "prove" / "proves" / "proven" | **0** | **0** | PASS |
| "demonstrate causally" | **0** | **0** | PASS |
| "strong evidence" | **0** | **0** | PASS |
| "full-text review" (without negation) | **0** | **0** | PASS |
| "systematic review" (without "scoping" qualifier) | **0** — always qualified as "scoping" or negated | **0** — always qualified | PASS |
| "the full papers show" | **0** | **0** | PASS |
| "effective" / "effectiveness" (as claim) | **0** — only used in negations: "not to evaluate whether sustainable design strategies work" | **0** — only in negations: "not an effectiveness review" | PASS |
| "best practice" | **0** | **0** | PASS |
| "significantly" (statistical claim) | **0** — only in quotation from SC04 claim text itself | **0** | PASS — flagged for monitoring |
| "meta-analysis" | **0** — only in negations | **0** — only in negations | PASS |
| "causal" / "causality" / "causation" | **0** — only in negations | **0** — only in negations | PASS |

---

## 2. Prohibited Words Scan — Chinese Drafts

| Prohibited Pattern | Found in Introduction | Found in Methods | Status |
|--------------------|----------------------|-----------------|--------|
| "本研究证明" | **0** | **0** | PASS |
| "全文显示" | **0** | **0** | PASS |
| "强证据表明" | **0** | **0** | PASS |
| "系统评价证实" | **0** | **0** | PASS |
| "有效性得到验证" | **0** | **0** | PASS |
| "被证明有效" | **0** | **0** | PASS |
| "显著改善" | **0** | **0** | PASS |
| "最佳实践" | **0** | **0** | PASS |
| "元分析" | **0** — only in negations | **0** — only in negations | PASS |
| "因果关系" | **0** — only in negations | **0** — only in negations | PASS |
| "全文系统综述" (claimed as status) | **0** — always negated: "本研究不是全文系统综述" | **0** — always negated | PASS |

---

## 3. Borderline Words — Monitored (Not Prohibited, But Watch)

### English

| Word/Phrase | Occurrences | Context | Risk Assessment |
|-------------|-------------|---------|-----------------|
| "significantly" | 1 (Introduction §1.1: "significantly affect") | Quoted from SC04 claim text: "Product design decisions significantly affect economic viability." This is part of the claim being reported, not an original claim by this study. | **Acceptable** — This is quotation of what the literature claims, not what this study claims. However, consider changing to "can affect" or "are reported to affect" in our own paraphrase. |
| "substantial" | 2 (Introduction §1.1: "expanded substantially"; §1.2: "contributions are substantial and valuable") | Descriptive use, not statistical. "Substantial" refers to volume/scope, not effect size. | **Acceptable** — conventional descriptive adjective. |
| "systematic" (as adjective, not "systematic review") | 3 (Introduction §1.2: "systematic pattern"; §1.7: "systematic diagnostic mapping"; Methods §2.5: "strict JSON schema") | Used as ordinary adjective meaning "methodical" or "structured," not claiming "systematic review" status. | **Acceptable** — but be aware that in Methods contexts, "systematic" may prime readers to expect PRISMA-level rigor. Prefer "structured" or "methodical" where ambiguity is possible. |
| "revealing" | 1 (Introduction §1.7: "revealing the fragmentation") | Could imply discovery of hidden truth. | **Low risk** — but "indicating" or "showing" would be more conservative. |
| "first" | 1 (Introduction §1.7: "first systematic diagnostic mapping") | Priority claim. Must be scoped: "to our knowledge, the first." | **Acceptable with "to our knowledge."** Already hedged in Chinese draft. English draft should add hedging. |

### Chinese

| Word/Phrase | Occurrences | Context | Risk Assessment |
|-------------|-------------|---------|-----------------|
| "显著" | 1 (引言§1.1: "显著的主题扩展") | Descriptive use meaning "notable/considerable," not statistical significance. | **Acceptable** — 中文"显著"在日常语境中表示"明显"，非统计术语。但在学术文本中建议替换为"实质性"或"明显的"。 |
| "首次" | 1 (引言§1.7: "本文首次对...进行系统性诊断映射") | Priority claim. | **Acceptable with hedging** — 建议加"据我们所知"或"在已有综述文献中"。 |
| "证明" | 1 (引言§1.3: "它们不'证明'工业设计的参与会改善结果") | Used in negation only. | **Acceptable** — 用于否定句，明确说"不证明"。 |

---

## 4. Required Replacements

### English Introduction

| Location | Current Text | Recommended Replacement | Reason |
|----------|-------------|------------------------|--------|
| §1.7 | "It provides the first systematic diagnostic mapping" | "To our knowledge, it provides the first systematic diagnostic mapping" | Add "to our knowledge" hedging for priority claim |
| §1.7 | "revealing the fragmentation" | "indicating the fragmentation" | "Indicating" is more conservative than "revealing" |
| §1.7 | "identifying a pattern of systematic under-specification" | (No change needed — already appropriately hedged as "identifying a pattern") | Borderline OK |

### English Methods

| Location | Current Text | Recommended Replacement | Reason |
|----------|-------------|------------------------|--------|
| §2.3 | "The most represented journals include" | (No change needed — descriptive statistic) | OK |
| §2.6 | "5 have medium evidence strength with no manual-check requirement" | (No change needed — reflects audit data) | OK |

### Chinese Introduction

| Location | Current Text | Recommended Replacement | Reason |
|----------|-------------|------------------------|--------|
| §1.7 | "本文首次对可持续设计研究（2015–2026）中的工业设计视角进行系统性诊断映射" | "据我们所知，本文首次对可持续设计研究（2015–2026）中的工业设计视角进行系统性诊断映射" | Add "据我们所知" hedging |
| §1.1 | "显著的主题扩展" | "实质性的主题扩展" or "明显的主题扩展" | Avoid "显著" which may be read as statistical |

### Chinese Methods

No required replacements identified. All numbers are accurate, all evidence boundaries are explicitly stated.

---

## 5. Positive Indicators

The following rhetorical patterns are used **correctly and consistently** across all four drafts:

| Pattern | Usage | Assessment |
|---------|-------|-----------|
| "根据摘要级证据" / "Based on abstract-level evidence" | 8+ times across drafts | **Good** — consistent hedging |
| "本研究不是全文系统综述" / "This is not a full-text systematic review" | Prominent in both §1.5 and §2.1 | **Good** — stated upfront and repeated |
| "不构成因果性结论" / "do not constitute causal conclusions" | In §1.5, §2.1, §2.6 | **Good** — reinforced at multiple locations |
| "指示性映射" / "indicative mapping" | Used to qualify conclusions throughout | **Good** — consistent conclusion-level framing |
| Negation-first framing ("不是...而是..." / "not...but...") | Core rhetorical strategy | **Good** — defines by what the study ISN'T before stating what it IS |
| "在本研究纳入的文献中" / "Within the literature included in this study" | Scope delimiter used repeatedly | **Good** — prevents overgeneralization |

---

## 6. Summary

| Metric | Count |
|--------|-------|
| Prohibited words found (EN) | **0** |
| Prohibited words found (CN) | **0** |
| Borderline words monitored (EN) | **5** |
| Borderline words monitored (CN) | **3** |
| Required replacements (EN) | **2** |
| Required replacements (CN) | **2** |
| Positive indicators confirmed | **6 patterns** |

**Overall risk assessment**: **LOW RISK** — All prohibited patterns are absent. Borderline items are minor and easily corrected. The drafts demonstrate consistent evidence-boundary discipline.

---

## 7. Recommended Actions Before Finalizing

1. [ ] EN Introduction §1.7: Add "To our knowledge" before "the first systematic diagnostic mapping"
2. [ ] EN Introduction §1.7: Change "revealing" to "indicating"
3. [ ] CN Introduction §1.7: Add "据我们所知" before "本文首次"
4. [ ] CN Introduction §1.1: Change "显著的主题扩展" to "实质性的主题扩展"
5. [ ] EN Introduction §1.1: Verify the SC04 quotation of "significantly affect" is clearly attributed as the literature's claim, not our own
6. [ ] CN Methods §2.4: Verify "恢复置信度范围为0.55–0.80" is explicitly scoped to recovered abstracts only (not all 50 records)
