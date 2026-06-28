# 08 — Methods & Limitations Boundary Language

**Date**: 2026-06-28
**Project**: 工业设计视角下的可持续设计
**Version**: v0.7.1 — Argument Reframing

---

## Purpose

This file provides **reusable, copy-paste-ready** boundary language for the Methods and Limitations sections of the manuscript. These statements are designed to be inserted directly into the manuscript to ensure consistent, transparent signaling of evidence constraints.

---

## Part A: Methods Section — Mandatory Evidence Boundary Paragraph

### Chinese (完整方法边界声明段落)

> **证据边界声明**
>
> 本研究定位为基于题录元数据、摘要与开放链接的AI辅助范围综述（AI-assisted scoping review based on bibliographic metadata, abstracts, and openly accessible links）。本研究**未进行全文系统综述**，没有本地PDF全文，未对任何纳入文献进行全文阅读或全文质量评估。
>
> 所有可用于实质性论证的证据均来自**摘要级别**（abstract-level）：
> - **原始可读摘要**（18篇，67条claims）：从Scopus和Web of Science检索时直接获取的完整摘要；
> - **恢复摘要**（26篇，62条claims）：通过OpenAlex API的倒排索引恢复的摘要，置信度范围为0.55–0.80；
> - **仅元数据**（6篇，0条实质性claims）：摘要不可获取或不可恢复的文献，仅用于趋势统计，排除于所有实质性论证。
>
> 50篇纳入文献涵盖2015–2026年，来自30种期刊。AI辅助工具用于文献筛选、摘要阅读和主题聚类，所有AI输出经过JSON格式验证、DOI一致性检验和证据级别确认。人工校验覆盖全部44篇可读摘要。
>
> 由于证据基础的摘要级别限制，本文的结论级别为 **mapping / scoping / indicative synthesis**，不构成因果性结论、效应量估计或强证明性结论。

### English (Complete Evidence Boundary Paragraph)

> **Evidence Boundary Statement**
>
> This study is an AI-assisted scoping review based on bibliographic metadata, abstracts, and openly accessible links. It **does not constitute a full-text systematic review**. No local PDF full texts were used; no included publication was read in full or assessed for full-text quality.
>
> All evidence used for substantive argumentation is **abstract-level**:
> - **Original readable abstracts** (n = 18, 67 claims): complete abstracts retrieved directly from Scopus and Web of Science;
> - **Recovered abstracts** (n = 26, 62 claims): abstracts reconstructed via the OpenAlex API inverted index, with recovery confidence ranging from 0.55 to 0.80;
> - **Metadata-only records** (n = 6, 0 substantive claims): records for which no abstract could be obtained or recovered, used exclusively for trend statistics and excluded from all substantive argumentation.
>
> The 50 included publications span 2015–2026 across 30 journals. AI-assisted tools were used for literature screening, abstract reading, and thematic clustering; all AI outputs underwent JSON format validation, DOI consistency checks, and evidence-level confirmation. Human verification covered all 44 readable abstracts.
>
> Given the abstract-level nature of the evidence base, the conclusions of this study are at the level of **mapping, scoping, and indicative synthesis**. They do not constitute causal conclusions, effect-size estimates, or strong evidentiary claims.

---

## Part B: In-Text Hedging Phrases — Ready to Use

### How to Describe Evidence Status Mid-Article

| Context | Chinese | English |
|---------|---------|---------|
| General statement | 根据摘要级证据 | Based on abstract-level evidence |
| Indicating pattern | 摘要级证据提示 | Abstract-level evidence suggests |
| Reporting distribution | 在44篇可读摘要中 | Across the 44 readable abstracts |
| Limiting scope | 在本研究纳入的文献中 | Within the literature included in this study |
| Attributing to literature | 文献摘要显示 | The abstracts indicate that |
| Weak signal | 摘要级模式显示 | The abstract-level pattern indicates |
| Recovery caveat | 通过OpenAlex恢复的摘要显示 | Abstracts recovered via OpenAlex indicate |
| Exclusion caveat | 6篇仅元数据文献排除于此分析 | Metadata-only records (n = 6) are excluded from this analysis |

### How to Describe What This Study CANNOT Do

| Context | Chinese | English |
|---------|---------|---------|
| No causation | 本文不声称因果关系 | This study does not claim causation |
| No effectiveness | 摘要级证据不能支持有效性评价 | Abstract-level evidence cannot support effectiveness evaluation |
| No generalization | 这些发现不应被推广至本样本之外 | These findings should not be generalized beyond the present sample |
| No completeness | 本文不声称穷尽所有相关文献 | This study does not claim to exhaust all relevant literature |
| No quality assessment | 本文未对纳入文献进行方法学质量评估 | This study did not conduct methodological quality assessment of included publications |
| Not systematic review | 本文不是全文系统综述 | This is not a full-text systematic review |

---

## Part C: Limitations Section — Seven-Item Structure

### Chinese

> **研究局限性**
>
> 本研究存在以下局限性，应在解读发现时予以考虑：
>
> **1. 证据基础限制（Foundational）。** 本研究的所有实质性分析基于44篇可读摘要。0篇全文被阅读或分析。摘要可能省略方法细节、样本特征、效应量和局限性讨论，因此本研究的主题归类和方法分布可能因全文信息而调整。
>
> **2. 摘要恢复技术限制（Technical）。** 26篇摘要通过OpenAlex倒排索引恢复，恢复置信度范围为0.55–0.80。倒排索引重建的摘要可能存在词序偏差、内容截断或术语丢失。尽管所有恢复摘要经过人工可读性审核，但与原始摘要的完全一致性无法保证。
>
> **3. 检索与筛选限制（Instrumental）。** 检索限于Scopus和Web of Science两个数据库，英文文献，2015–2026年。工业设计实践者发表的会议论文、非英文文献（如中文、日文、韩文设计期刊）和灰色文献未被纳入。"工业设计视角"的操作化定义可能排除了使用不同术语或不以学科标签自我认同的相关研究。
>
> **4. 学科代表性限制（Structural）。** 工业设计学者可能在设计研究专属期刊（如Design Studies, Design Issues, International Journal of Design）发表，这些期刊在Scopus/WoS中的索引率和引用可见度可能低于工程和环境科学期刊。因此，本诊断中的"缺席"可能部分反映索引偏差而非真正的学科缺位。
>
> **5. 语言与数据库限制（Linguistic）。** 仅纳入英文文献。非英文设计研究传统（特别是意大利、北欧、日本、韩国和中国的设计研究社群）的贡献未被捕捉。
>
> **6. 样本量限制（Sample Size）。** 50篇文献在某些主题（如设计教育仅2篇）中提供的信息有限。主题内分析（如比较不同设计教育方法）因样本不足而不可行。
>
> **7. AI辅助方法限制（AI-Methodological）。** AI辅助的主题聚类和claim提取虽然经过人工校验，但可能遗漏人工阅读能捕捉的细微差异和隐含论点。建议将本研究的映射结果视为**可检验的假说**而非**确定的发现**。人工全文系统综述可能确认、修正或推翻本文的诊断。
>
> **结论级别重申。** 基于以上限制，本研究的结论应被理解为**指示性范围映射和研究议程设定**（indicative scoping mapping and research agenda-setting），而非可持续设计研究状态的确定性评价。

### English

> **Limitations**
>
> The following limitations should be considered when interpreting the findings:
>
> **1. Evidence base limitation (Foundational).** All substantive analysis is based on 44 readable abstracts. Zero full texts were read or analyzed. Abstracts may omit methodological details, sample characteristics, effect sizes, and limitation discussions; therefore, the thematic classifications and methodological distributions reported here may be refined by full-text information.
>
> **2. Abstract recovery limitation (Technical).** Twenty-six abstracts were recovered via the OpenAlex inverted index, with recovery confidence ranging from 0.55 to 0.80. Inverted-index reconstruction may introduce word-order deviations, content truncation, or terminology loss. Although all recovered abstracts underwent human readability review, exact correspondence with original abstracts cannot be guaranteed.
>
> **3. Search and screening limitation (Instrumental).** The search was limited to Scopus and Web of Science, English-language publications, 2015–2026. Conference papers by industrial design practitioners, non-English literature (e.g., Chinese, Japanese, Korean design journals), and grey literature were not included. The operationalization of "industrial design perspective" may exclude relevant research that uses different terminology or does not self-identify with the disciplinary label.
>
> **4. Disciplinary representation limitation (Structural).** Industrial design scholars may publish in design-specific journals (e.g., Design Studies, Design Issues, International Journal of Design), whose indexing rates and citation visibility in Scopus/WoS may be lower than those of engineering and environmental science journals. The "absence" diagnosed in this study may therefore partially reflect indexing bias rather than genuine disciplinary absence.
>
> **5. Language and database limitation (Linguistic).** Only English-language publications were included. Contributions from non-English design research traditions (notably Italian, Nordic, Japanese, Korean, and Chinese design research communities) were not captured.
>
> **6. Sample size limitation (Sample Size).** Fifty publications provide limited information in certain themes (e.g., design education, n = 2). Within-theme analyses (e.g., comparing different design education approaches) were infeasible due to insufficient sample size.
>
> **7. AI-assisted method limitation (AI-Methodological).** AI-assisted thematic clustering and claim extraction, although human-verified, may miss nuances and implicit arguments that human reading would capture. We recommend that the mapping results of this study be treated as **testable hypotheses** rather than **definitive findings**. A human-conducted full-text systematic review may confirm, revise, or overturn the diagnosis presented here.
>
> **Conclusion level restatement.** In light of the above limitations, the conclusions of this study should be interpreted as **indicative scoping mapping and research agenda-setting**, not as definitive assessment of the state of sustainable design research.

---

## Part D: Abstract-Level Caveat — For Use in Every Substantive Section

### Chinese (通用段落，可置于每个实质性章节开头)

> **本章证据声明。** 本章所有实质性分析基于44篇可读摘要（18篇原始 + 26篇OpenAlex恢复）。未使用全文证据。所有关于主题分布、方法使用和框架引用的陈述应理解为基于摘要级信息的范围映射，而非全文验证的系统综述发现。6篇仅元数据文献已排除。

### English (Generic paragraph for each substantive section)

> **Evidence note for this section.** All substantive analysis in this section is based on 44 readable abstracts (18 original + 26 recovered via OpenAlex). No full-text evidence was used. All statements about thematic distribution, method usage, and framework citation should be interpreted as scoping mappings based on abstract-level information, not as full-text-verified systematic review findings. Metadata-only records (n = 6) have been excluded.

---

## Part E: One-Sentence Versions

For use in abstracts, introductions, and figure captions:

| Language | One-Sentence Boundary Statement |
|----------|--------------------------------|
| CN | 本研究为基于44篇摘要的AI辅助范围综述，未进行全文系统综述，结论限于范围映射级别。 |
| EN | This is an AI-assisted scoping review of 44 abstracts; it is not a full-text systematic review, and conclusions are at the level of indicative mapping. |
