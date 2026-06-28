# 07 — Claims Allowed and Forbidden

**Date**: 2026-06-28
**Project**: 工业设计视角下的可持续设计
**Version**: v0.7.1 — Argument Reframing

---

## Evidence Base Summary

| Metric | Value |
|--------|-------|
| Total claims | 129 |
| Synthesized claims | 20 (SC01–SC20) |
| Evidence level | 100% abstract_only |
| core_evidence | 0 |
| full_text_read | 0 |

---

## Part A: Claims That CAN Be Written

### Tier 1: Strongest Diagnostic Claims (use as primary evidence)

These 5 claims have **medium** evidence strength and confidence, and directly support the diagnostic argument. Use without excessive hedging (but always with "根据摘要级证据").

| ID | Claim | Usage |
|----|-------|-------|
| **SC03** | Technical barriers to circular product design are well-studied, but UX barriers are critically under-researched (only 3/33 CE-PSS papers address UX). | **Primary diagnostic signal**: Core ID competency (UX) systematically absent from CE literature. Use in §4.2, §4.3, §5.2. |
| **SC04** | Product design decisions significantly affect economic viability of end-of-use value recovery, yet designers lack practical tools for early-stage integration. | **Tool gap signal**: ID practitioners excluded from tool development. Use in §4.2, §5.3. |
| **SC14** | Sustainable design research is fragmented across eco-design, CE, PSS, and design education domains with limited integration. | **Fragmentation signal**: Premise 2 of argument chain. Use in §3.2, §5.1, §6.1. |
| **SC15** | The industrial design perspective is under-specified compared to engineering, management, and environmental science perspectives. | **Core diagnostic claim**: Premise 3-4 of argument chain. Use throughout. |
| **SC20** | Design education for sustainability is the least-researched theme (2/44 papers), despite being critical for developing future designers' competencies. | **Quantitative absence signal**: Only 2/44 papers. Use in §4.1, §4.3, §5.4. |

---

### Tier 2: Usable with Hedging (use with explicit caveats)

These 7 claims have **low-to-medium** evidence strength. Use with explicit hedging language and avoid over-claiming.

| ID | Claim | Hedging Required |
|----|-------|-----------------|
| **SC01** | Design for Sustainability has evolved from product-centric eco-design to system-level socio-technical innovation. | "根据摘要级证据，DfS呈现从产品到系统的演化趋势" (NOT "DfS已经实现了从产品到系统的演化") |
| **SC02** | Circular product design strategies can be organized around multiple resource loops: slowing, closing, bio-inspired, and bio-based. | "摘要级证据提示循环设计策略可按四个回路组织" (NOT "循环设计策略包括四个回路") |
| **SC05** | Repair-integrated design education can develop circular design competencies in novice designers (3-year, 52-project study, 12 insights). | "一项单一机构3年干预研究提示..." — must specify single-institution limitation |
| **SC06** | LCA and computational methods (WECG, feature-based carbon footprint, TQLCA) provide quantitative frameworks for low-carbon design, validated through single case studies. | Must specify "主要通过单产品案例研究验证" and engineering-origin |
| **SC07** | PSS design represents a key strategy for decoupling value from material consumption, but faces consumer acceptance barriers and requires new designer competencies. | "摘要级文献将PSS定位为..." (NOT "PSS是实现脱钩的关键策略") — attribute to literature, not assert as fact |
| **SC09** | Circularity indicators can be mapped onto the engineering design process, but industrial designers are rarely involved in indicator design and validation. | "摘要级证据显示设计师参与指标开发有限" — this is the diagnostic use; avoid claiming "never" |
| **SC10** | Data-driven approaches (AI, neural networks, knowledge graphs) are increasingly applied to sustainable design, but sustainability outcomes connection remains underdeveloped. | "694篇smart product/service design论文中与可持续性结果的联系仍不紧密" — cite the specific number, don't generalize |

---

### Tier 3: Methodological and Descriptive Claims (always allowed)

These are not substantive claims about sustainable design — they describe the study's own methods and descriptive statistics. They require no hedging beyond standard methodological transparency.

| Claim Type | Example |
|------------|---------|
| Literature counts | "纳入50篇文献，44篇可读摘要" |
| Theme distribution | "T01约11篇，T06仅2篇" |
| Method distribution | "案例研究(~10篇)是最常用的方法" |
| Journal distribution | "50篇文献分布于30种期刊" |
| Temporal distribution | "2015-2017年约9篇，2024-2026年约3篇" |
| Recovery statistics | "26篇摘要通过OpenAlex恢复，6篇不可恢复" |
| AI method description | "AI辅助阅读生成129条claims，经人工校验" |

---

## Part B: Claims That MUST NOT Be Written

### Eight Categories of Absolute Prohibition

#### Category 1: Causal Claims

| Forbidden Pattern | Example of What NOT to Write | Why |
|------------------|------------------------------|-----|
| X 导致 Y | "工程视角的主导导致了工业设计视角的边缘化" | 0 causal evidence |
| X 造成 Y | "碎片化的知识结构造成了实践转化的困难" | Abstract level cannot support causation |
| X 决定了 Y | "学科背景决定了研究者对可持续设计问题的定义方式" | Plausible but unsubstantiated |

**Replace with**: "摘要级证据显示X与Y同时出现" / "观察到的模式提示X与Y之间存在关联"

---

#### Category 2: Effectiveness Claims

| Forbidden Pattern | Example of What NOT to Write |
|------------------|------------------------------|
| X 被证明有效 | "LCA被证明是有效的生态设计工具" |
| X 改善了 Y | "PSS设计改善了资源效率" |
| X 降低了 Y | "循环设计策略降低了环境影响" |
| X 优于 Y | "循环产品设计优于传统生态设计" |

**Replace with**: "文献中广泛使用X方法" / "X方法在Y篇文献中被应用于Z场景"

---

#### Category 3: Magnitude / Quantitative Claims Beyond Descriptive Statistics

| Forbidden Pattern | Example of What NOT to Write |
|------------------|------------------------------|
| 显著 (statistically) | "工程方法显著多于设计方法" (if not statistically tested) |
| 大多数 | "大多数研究采用LCA方法" (without exact count) |
| 普遍 | "循环经济框架被普遍采用" |
| 大幅 | "可持续设计文献大幅增长" |

**Replace with**: Use descriptive counts: "约5篇采用LCA方法" / "12篇文献涉及循环经济框架"

---

#### Category 4: Comparative Performance / Superiority Claims

| Forbidden Pattern | Example of What NOT to Write |
|------------------|------------------------------|
| X 比 Y 更有效 | "循环设计策略比生态设计策略更有效" |
| X 方法优于 Y 方法 | "基于图论的LCA优于传统LCA" |
| X 产生了更好的结果 | "设计驱动的创新产生了更好的可持续性结果" |

**Replace with**: "文献中X方法被应用于A场景，Y方法被应用于B场景"

---

#### Category 5: Generalization Beyond Evidence Base

| Forbidden Pattern | Example of What NOT to Write |
|------------------|------------------------------|
| "可持续设计研究~~普遍~~..." | Generalizing from 50 papers |
| "~~所有~~可持续设计..." | No basis for universality |
| "可持续设计领域~~已经~~..." | 50 papers in English only |
| Claims about non-English, non-indexed, or practitioner literature | Outside evidence scope |

**Replace with**: "在本研究纳入的50篇英文文献中..."

---

#### Category 6: Best Practice / Normative Guidance Claims

| Forbidden Pattern | Example of What NOT to Write |
|------------------|------------------------------|
| "设计师应该..." | Cannot prescribe from abstract-level scoping review |
| "最佳实践是..." | No basis for "best" |
| "推荐采用..." | Scoping reviews map, they don't recommend |
| "企业应当..." | Beyond scoping review mandate |

**Replace with**: "文献中报告了以下设计策略..." (descriptive) / "未来研究可探索..." (agenda, not guidance)

---

#### Category 7: Definitive Gap Claims Without Hedging

| Forbidden Pattern | Example of What NOT to Write |
|------------------|------------------------------|
| "~~没有~~研究关注X" | May exist outside the 50-record pool |
| "X领域~~完全空白~~" | Cannot claim completeness from 50 papers |
| "~~从未~~有研究..." | 44 abstracts cannot justify "never" |

**Replace with**: "在本研究纳入的文献中，X主题仅2篇" / "摘要级证据显示X领域研究稀少"

---

#### Category 8: Full-Text-Implied Claims

| Forbidden Pattern | Example of What NOT to Write |
|------------------|------------------------------|
| "全文分析显示" | 0 full_text_read |
| "详细审查发现" | Implies full-text access |
| "深入分析表明" | Implies deeper reading than abstracts |
| "研究发现" (without hedging) | Implies robust evidence |

**Replace with**: "摘要级证据提示" / "文献摘要显示" / "根据纳入文献的摘要"

---

## Part C: Specific SC Claims — Too Weak to Use

These 3 claims have **low** evidence strength and confidence. Use only as supplementary illustrations with strong hedging, or omit entirely.

| ID | Claim | Issue | Recommendation |
|----|-------|-------|----------------|
| **SC13** | Fashion/textiles represent the second most environmentally destructive industry after oil, with up to 95% of landfilled textiles potentially recyclable. | Low strength, low confidence. Sensational claim. Likely from a single abstract. | **OMIT** or use only as: "一篇摘要级别文献声称..." |
| **SC16** | Speculative and open design approaches (spimes, open design for CE) offer visionary directions but lack empirical validation. | Low strength, low confidence. Speculative concepts with no empirical basis in the pool. | **OMIT** unless needed to illustrate the "speculative fringe" |
| **SC18** | Circular Material Libraries can serve as user-oriented design tools to promote regional circular economy and industrial symbiosis. | Low strength, low confidence. Single-study claim. | Use as **illustration only**: "例如，有研究提出循环材料库可作为面向设计师的工具 [[SC18]]，但这一主张尚需验证" |

---

## Part D: Quick Reference — Claim Usage Matrix

| Claim | Tier | Primary Use | Key Restriction |
|-------|------|-------------|-----------------|
| SC01 | 2 (Hedged) | P1: DfS evolution context | Don't claim completed evolution |
| SC02 | 2 (Hedged) | P1: Circular design framework | Don't claim framework is validated |
| SC03 | 1 (Strong) | P4: UX gap diagnosis | Ready to use |
| SC04 | 1 (Strong) | P4: Tool gap diagnosis | Ready to use |
| SC05 | 2 (Hedged) | T03: Repair education | Must state single-institution |
| SC06 | 2 (Hedged) | P3: Engineering methods dominance | Must state single-case validation |
| SC07 | 2 (Hedged) | P1: PSS context | Attribute to literature, not assert |
| SC08 | 2 (Hedged) | T05: Bio-based materials | Low-to-medium confidence |
| SC09 | 2 (Hedged) | P4: Designer exclusion from indicators | Diagnostic use, avoid "never" |
| SC10 | 2 (Hedged) | P5: Computational trend | Cite specific number, don't generalize |
| SC11 | 2 (Hedged) | T02: Disassembly strategies | Niche application (metal products) |
| SC12 | 2 (Hedged) | T01: Cross-functional processes | Low-to-medium confidence |
| SC13 | OMIT | — | Low strength, low confidence |
| SC14 | 1 (Strong) | P2: Fragmentation | Ready to use |
| SC15 | 1 (Strong) | P3-P4: Core diagnosis | Ready to use |
| SC16 | OMIT | — | Low strength, low confidence |
| SC17 | 2 (Hedged) | T01: Eco-design barriers | Low-to-medium confidence |
| SC18 | OMIT | — | Low strength, low confidence |
| SC19 | 2 (Hedged) | T02: Data centre example | Niche application |
| SC20 | 1 (Strong) | P4: Education gap | Ready to use |
