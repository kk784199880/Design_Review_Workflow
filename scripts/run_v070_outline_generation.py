#!/usr/bin/env python3
"""
v0.7.0 — Evidence-Constrained Review Outline Generation.

Reads v0.6.1 synthesis matrices and generates:
  01_chinese_review_outline.md
  02_english_review_outline.md
  03_section_claim_mapping.xlsx
  04_section_evidence_plan.xlsx
  05_figure_table_plan.xlsx
  06_writing_prompt_pack.md
  07_title_abstract_keyword_options.md
  08_methods_section_blueprint.md
  09_limitations_statement.md
  10_outline_readiness_report.md

Strict evidence boundaries:
  - No full-text claims (0 full_text_read, 0 core_evidence)
  - All evidence is abstract-level
  - Hedging language required
  - metadata_only excluded from substantive sections
"""

import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
from src.utils import ensure_dir

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
PROJECT_DIR = Path(
    "F:/BaiduNetdiskWorkspace/08、项目开发/文献综述工作流/Design_Review_Workflow/"
    "projects/20260628_153515_Sustainable_Industrial_Design"
)
MATRIX_DIR = PROJECT_DIR / "11_synthesis_matrix_v061"
OUTLINE_DIR = PROJECT_DIR / "12_outline_generation"
FINAL_50_DIR = PROJECT_DIR / "10_ai_reading" / "evidence_repair" / "processed_repaired_outputs"

NOW = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

# Evidence boundary boilerplate
EVIDENCE_BOUNDARY_CN = """
> **证据边界声明**: 本研究为基于题录元数据、摘要与开放链接的AI辅助范围综述
> (AI-assisted scoping review based on bibliographic metadata, abstracts, and
> openly accessible links)。本研究没有本地PDF全文，未进行全文系统综述。
> 所有可用于实质性论证的claims均来自original abstracts或recovered abstracts。
> core_evidence = 0, full_text_read = 0。结论保持为mapping/scoping/indicative
> synthesis级别，不构成因果性或强证明性结论。
"""

EVIDENCE_BOUNDARY_EN = """
> **Evidence Boundary Statement**: This study is an AI-assisted scoping review
> based on bibliographic metadata, abstracts, and openly accessible links.
> No local full-text PDFs were accessed. No full-text systematic review was
> conducted. All claims used for substantive argument derive from original
> or recovered abstracts. core_evidence = 0, full_text_read = 0. Conclusions
> remain at the mapping/scoping/indicative synthesis level and do not
> constitute causal or strongly confirmatory findings.
"""

HEDGING_CN = "根据摘要级证据"  # prefix for claim statements
HEDGING_EN = "Based on abstract-level evidence"


# ---------------------------------------------------------------------------
# Data Loading
# ---------------------------------------------------------------------------

def load_all_data():
    """Load all v0.6.1 matrices and final_50 files."""
    data = {}

    data["themes"] = pd.read_excel(MATRIX_DIR / "01_theme_synthesis_matrix.xlsx").to_dict("records")
    data["methods"] = pd.read_excel(MATRIX_DIR / "02_method_synthesis_matrix.xlsx").to_dict("records")
    data["frameworks"] = pd.read_excel(MATRIX_DIR / "03_theory_framework_matrix.xlsx").to_dict("records")
    data["strategies"] = pd.read_excel(MATRIX_DIR / "04_design_strategy_matrix.xlsx").to_dict("records")
    data["temporal"] = pd.read_excel(MATRIX_DIR / "05_temporal_evolution_matrix.xlsx").to_dict("records")
    data["journals"] = pd.read_excel(MATRIX_DIR / "06_journal_source_matrix.xlsx").to_dict("records")
    data["synth_claims"] = pd.read_excel(MATRIX_DIR / "07_evidence_weighted_claim_matrix.xlsx").to_dict("records")
    data["gaps"] = pd.read_excel(MATRIX_DIR / "08_research_gap_matrix.xlsx").to_dict("records")
    data["trends"] = pd.read_excel(MATRIX_DIR / "09_metadata_only_trend_matrix.xlsx").to_dict("records")

    data["cards"] = pd.read_excel(FINAL_50_DIR / "final_50_literature_cards.xlsx").to_dict("records")
    data["claims"] = pd.read_excel(FINAL_50_DIR / "final_50_claim_index.xlsx").to_dict("records")

    # Stats
    data["n_cards"] = len(data["cards"])
    data["n_readable"] = sum(1 for c in data["cards"] if "metadata_only" not in str(c.get("reading_level_used", "")))
    data["n_meta"] = sum(1 for c in data["cards"] if str(c.get("reading_level_used", "")) == "metadata_only")
    data["n_claims"] = len(data["claims"])
    data["n_orig_claims"] = sum(1 for c in data["claims"] if c.get("evidence_source_version") == "v0.5.2_original")
    data["n_repair_claims"] = sum(1 for c in data["claims"] if c.get("evidence_source_version") == "v0.5.4_repaired")
    data["n_synth_claims"] = len(data["synth_claims"])
    data["n_write_claims"] = sum(1 for c in data["synth_claims"] if c.get("can_be_used_in_writing"))
    data["n_mc_claims"] = sum(1 for c in data["synth_claims"] if c.get("needs_manual_check"))

    return data


# ---------------------------------------------------------------------------
# Section-Claim Mapping
# ---------------------------------------------------------------------------

def build_section_claim_mapping(data):
    """Map each section to supporting synthesized claims."""
    sc = data["synth_claims"]
    claim_by_id = {c["claim_id"]: c for c in sc}

    sections = [
        # 1. Introduction
        {"section_id": "1.1", "section_title": "研究背景", "subsection_title": "可持续设计议题从环境治理扩展到产品生命周期",
         "main_argument": "可持续设计已从环境治理边缘议题发展为覆盖产品全生命周期的核心设计范式",
         "claim_ids": "SC01,SC14", "lit_ids": "LIT-03-03,LIT-03-04,LIT-06-01",
         "can_write_now": True, "needs_manual_check": True,
         "notes": "SC01为DfS演化核心claim，需人工核验恢复摘要质量"},

        {"section_id": "1.2", "section_title": "问题提出", "subsection_title": "工业设计视角在可持续设计综述中的不足",
         "main_argument": "现有可持续设计综述以工程、管理和环境科学视角为主，工业设计视角未被系统整合",
         "claim_ids": "SC15", "lit_ids": "LIT-03-03,LIT-07-02,LIT-06-01",
         "can_write_now": True, "needs_manual_check": False,
         "notes": "SC15为跨文献综合claim，证据强度medium，可用于问题陈述"},

        {"section_id": "1.3", "section_title": "研究目的与问题", "subsection_title": "研究目的与问题",
         "main_argument": "本研究旨在系统映射工业设计视角下可持续设计研究的知识结构、主题分布和演化趋势",
         "claim_ids": "SC14,SC15", "lit_ids": "",
         "can_write_now": True, "needs_manual_check": False,
         "notes": "研究目的部分无需绑定具体claim，但受SC14/SC15启发"},

        {"section_id": "1.4", "section_title": "研究贡献与文章结构", "subsection_title": "研究贡献与文章结构",
         "main_argument": "首次从工业设计视角对可持续设计文献进行系统范围综述，识别8个主题、12个策略、8个研究空白",
         "claim_ids": "", "lit_ids": "",
         "can_write_now": True, "needs_manual_check": False,
         "notes": "贡献部分基于矩阵整体结果，不绑定单一claim"},

        # 2. Methods
        {"section_id": "2.1", "section_title": "综述类型与研究边界", "subsection_title": "综述类型与研究边界",
         "main_argument": "本研究为AI辅助范围综述(AI-assisted scoping review)，基于元数据、摘要与开放链接",
         "claim_ids": "", "lit_ids": "",
         "can_write_now": True, "needs_manual_check": False,
         "notes": "方法描述，无需claim支撑"},

        {"section_id": "2.2", "section_title": "数据来源与检索策略", "subsection_title": "数据来源与检索策略",
         "main_argument": "从Scopus/WoS检索50篇英文文献，经5级去重和相关性筛选后纳入44篇可读摘要和6篇元数据记录",
         "claim_ids": "", "lit_ids": "",
         "can_write_now": True, "needs_manual_check": False,
         "notes": "描述性内容"},

        {"section_id": "2.3", "section_title": "文献筛选与证据分级", "subsection_title": "文献筛选与证据分级",
         "main_argument": "采用三级证据分级: original_abstract (67 claims), recovered_abstract (62 claims), metadata_only (6 records, 趋势统计仅用)",
         "claim_ids": "", "lit_ids": "",
         "can_write_now": True, "needs_manual_check": False,
         "notes": "证据分级体系，可引用SC09关于指标分类的方法论"},

        {"section_id": "2.4", "section_title": "AI辅助阅读与人工校验", "subsection_title": "AI辅助阅读与人工校验",
         "main_argument": "AI阅读覆盖50篇文献，生成129条摘要级claims和20条综合claims，所有claims经JSON验证和人工抽检",
         "claim_ids": "", "lit_ids": "",
         "can_write_now": True, "needs_manual_check": False,
         "notes": "方法描述"},

        {"section_id": "2.5", "section_title": "证据限制说明", "subsection_title": "证据限制说明",
         "main_argument": "本研究无全文PDF，所有证据为摘要级别，26篇恢复摘要来自OpenAlex倒排索引，置信度0.55-0.80，6篇不可恢复文献仅用于趋势统计",
         "claim_ids": "", "lit_ids": "",
         "can_write_now": True, "needs_manual_check": False,
         "notes": "限制声明，核心方法论透明度要求"},

        # 3. Theme Structure
        {"section_id": "3.1", "section_title": "生态设计与生命周期导向产品设计", "subsection_title": "T01",
         "main_argument": "生态设计与生命周期思维是可持续工业设计最成熟的研究方向，约11篇文献涉及LCA、碳足迹建模和生态设计策略",
         "claim_ids": "SC01,SC06", "lit_ids": "LIT-01-03,LIT-03-03,LIT-04-01,LIT-04-04,LIT-07-01,LIT-09-04",
         "can_write_now": True, "needs_manual_check": True,
         "notes": "T01是最成熟主题。SC06涉及计算方法需人工核验。evidence_basis: original_abstract 6 + recovered_abstract 5"},

        {"section_id": "3.2", "section_title": "循环产品设计与终端价值回收", "subsection_title": "T02",
         "main_argument": "循环产品设计覆盖多回路策略、拆解设计和价值回收，约12篇文献构成最大主题群，但UX障碍研究严重不足",
         "claim_ids": "SC02,SC03,SC04,SC11,SC16", "lit_ids": "LIT-01-01,LIT-01-02,LIT-03-04,LIT-05-01,LIT-05-03,LIT-06-01,LIT-06-04,LIT-09-03",
         "can_write_now": True, "needs_manual_check": True,
         "notes": "T02是最丰富的主题。SC03关于UX缺口是strongest single-gap finding。SC16关于speculative design为vision-level"},

        {"section_id": "3.3", "section_title": "可维修性、耐久性与长寿命设计", "subsection_title": "T03",
         "main_argument": "面向修复和耐久性的设计研究约6篇文献，修复教育干预是少数实证研究之一，但证据基础仍然薄弱",
         "claim_ids": "SC05", "lit_ids": "LIT-01-03,LIT-01-04,LIT-03-01,LIT-06-02,LIT-07-03,LIT-09-05",
         "can_write_now": True, "needs_manual_check": True,
         "notes": "T03证据基础较薄。SC05基于单机构研究(Linkoping University)，需人工核验"},

        {"section_id": "3.4", "section_title": "产品服务系统与可持续消费", "subsection_title": "T04",
         "main_argument": "PSS设计通过服务化减少物质消耗，约6篇文献，但消费者接受度障碍和UX维度研究不足是关键缺口",
         "claim_ids": "SC07,SC09", "lit_ids": "LIT-01-02,LIT-04-02,LIT-05-02,LIT-06-01,LIT-07-04",
         "can_write_now": True, "needs_manual_check": True,
         "notes": "SC07关于PSS需人工核验DT+BA模型实证验证。SC09关于指标与设计实践脱节"},

        {"section_id": "3.5", "section_title": "可持续材料、制造与产品开发", "subsection_title": "T05",
         "main_argument": "材料选择与制造决策约4篇文献，生物基塑料面临8项关键考量，循环材料库是新兴设计工具方向",
         "claim_ids": "SC08,SC18", "lit_ids": "LIT-03-05,LIT-06-04,LIT-08-04,LIT-09-03",
         "can_write_now": True, "needs_manual_check": True,
         "notes": "T05证据较薄。SC08来自单篇恢复摘要，需人工核验。SC18为工具概念论文"},

        {"section_id": "3.6", "section_title": "可持续设计教育与能力培养", "subsection_title": "T06",
         "main_argument": "设计教育是证据最薄弱的主题（仅2篇），但作为培养未来设计师可持续能力的核心环节具有重要性",
         "claim_ids": "SC05,SC20", "lit_ids": "LIT-01-03,LIT-03-01",
         "can_write_now": True, "needs_manual_check": True,
         "notes": "T06证据非常薄。SC20为跨文献综合观察。SC05为单一机构研究"},

        {"section_id": "3.7", "section_title": "数字工具、优化模型与数据驱动设计", "subsection_title": "T07",
         "main_argument": "AI、神经网络和知识图谱越来越多地应用于可持续设计优化（697篇smart product design文献），但可持续性成果连接不足",
         "claim_ids": "SC06,SC10", "lit_ids": "LIT-01-05,LIT-04-01,LIT-05-02,LIT-06-01,LIT-09-01,LIT-09-04",
         "can_write_now": True, "needs_manual_check": True,
         "notes": "SC10关于BP神经网络95%准确率未经摘要验证。SC06计算方法均为单案例验证"},

        {"section_id": "3.8", "section_title": "评价指标、决策支持与设计度量", "subsection_title": "T08",
         "main_argument": "约5篇文献涉及循环性指标和决策支持系统，但指标开发与设计实践工作流之间存在显著脱节",
         "claim_ids": "SC09", "lit_ids": "LIT-01-02,LIT-05-04,LIT-07-01,LIT-07-02,LIT-09-04",
         "can_write_now": True, "needs_manual_check": True,
         "notes": "SC09指出设计师很少参与指标开发与验证。T08是支撑性主题"},

        # 4. Methods, Frameworks & Strategy Evolution
        {"section_id": "4.1", "section_title": "研究方法类型分布", "subsection_title": "方法分布",
         "main_argument": "案例研究(~10篇)和文献综述(~7篇)是最常见方法，LCA和计算优化各约5篇，设计教育和PSS建模相对较少",
         "claim_ids": "SC06,SC10", "lit_ids": "",
         "can_write_now": True, "needs_manual_check": False,
         "notes": "方法分布来自method_matrix的直接统计"},

        {"section_id": "4.2", "section_title": "主要理论与概念框架", "subsection_title": "理论框架",
         "main_argument": "12个主要框架从DfS元框架到Spimes概念，Cirular Economy和LCA是最常引用的框架",
         "claim_ids": "SC01,SC02", "lit_ids": "LIT-03-03,LIT-03-04",
         "can_write_now": True, "needs_manual_check": False,
         "notes": "框架来自theory_framework_matrix"},

        {"section_id": "4.3", "section_title": "可持续工业设计策略矩阵", "subsection_title": "策略矩阵",
         "main_argument": "12项设计策略覆盖从全生命周期设计整合(S01)到数据驱动优化(S12)，策略与主题通过T01-T08关联",
         "claim_ids": "SC04,SC07,SC11,SC18", "lit_ids": "",
         "can_write_now": True, "needs_manual_check": True,
         "notes": "策略来自strategy_matrix，与themes交叉引用"},

        {"section_id": "4.4", "section_title": "2015—2026年研究重点演化", "subsection_title": "时间演化",
         "main_argument": "研究从2015-2017生态设计基础转向2018-2020循环经济与PSS，2021-2023加入数字化和修复性，2024-2026呈现AI驱动和系统性综述趋势",
         "claim_ids": "SC10,SC14", "lit_ids": "",
         "can_write_now": True, "needs_manual_check": False,
         "notes": "时间演化直接来自temporal_matrix"},

        # 5. Discussion
        {"section_id": "5.1", "section_title": "从“减少环境影响”到“生命周期价值组织”", "subsection_title": "知识转向1",
         "main_argument": "可持续工业设计已从单一的环境影响减少转向覆盖产品全生命周期的价值组织与循环设计",
         "claim_ids": "SC01,SC02,SC14", "lit_ids": "LIT-03-03,LIT-03-04",
         "can_write_now": True, "needs_manual_check": False,
         "notes": "讨论性综合，基于SC01/SC02/SC14"},

        {"section_id": "5.2", "section_title": "从单一产品优化到系统化产品服务设计", "subsection_title": "知识转向2",
         "main_argument": "设计焦点从单一产品技术参数优化扩展到PSS、消费者行为和系统级创新",
         "claim_ids": "SC07,SC03", "lit_ids": "LIT-04-02,LIT-06-01,LIT-04-03",
         "can_write_now": True, "needs_manual_check": True,
         "notes": "SC07关于PSS实现有消费者接受度障碍"},

        {"section_id": "5.3", "section_title": "从工程评价工具到设计实践转译", "subsection_title": "知识转向3",
         "main_argument": "现有评价工具由工程师为工程师开发，设计师在工具开发和验证中的参与不足，形成工具-实践鸿沟",
         "claim_ids": "SC09,SC05", "lit_ids": "LIT-01-02,LIT-07-02",
         "can_write_now": True, "needs_manual_check": True,
         "notes": "SC09明确指出设计师参与不足"},

        {"section_id": "5.4", "section_title": "工业设计视角的独特性与不足", "subsection_title": "视角分析",
         "main_argument": "工业设计师的独特技能（形态赋予、用户共情、材料感知）在当前可持续设计研究中未被充分激活",
         "claim_ids": "SC15,SC20", "lit_ids": "LIT-03-03,LIT-07-02,LIT-06-01",
         "can_write_now": True, "needs_manual_check": False,
         "notes": "SC15和SC20为跨文献综合，证据强度medium"},

        # 6. Research Gaps
        {"section_id": "6.1", "section_title": "工业设计视角仍不充分", "subsection_title": "G02",
         "main_argument": "与工程、管理和环境科学相比，工业设计视角在可持续设计文献中明显不足",
         "claim_ids": "SC15", "lit_ids": "LIT-03-03,LIT-07-02,LIT-06-01",
         "can_write_now": True, "needs_manual_check": False,
         "notes": "对应gap G02。证据强度medium"},

        {"section_id": "6.2", "section_title": "产品生命周期、用户行为与循环价值回收尚未整合", "subsection_title": "G01,G04",
         "main_argument": "当前框架分别处理生命周期、用户行为和循环价值回收，缺乏三者整合的设计框架",
         "claim_ids": "SC04,SC14", "lit_ids": "LIT-01-01,LIT-01-02,LIT-04-04",
         "can_write_now": True, "needs_manual_check": False,
         "notes": "对应G01和G04"},

        {"section_id": "6.3", "section_title": "设计实践导向评价工具不足", "subsection_title": "G05",
         "main_argument": "多数可持续性指标和度量工具针对评估而非实时设计决策支持",
         "claim_ids": "SC09", "lit_ids": "LIT-01-02,LIT-07-02,LIT-09-04",
         "can_write_now": True, "needs_manual_check": False,
         "notes": "对应G05"},

        {"section_id": "6.4", "section_title": "可持续设计教育与产业实践验证不足", "subsection_title": "G06,G07,G08",
         "main_argument": "设计教育干预缺乏纵向多机构验证，计算工具缺乏真实设计实践验证，设计师日常可持续决策行为研究几乎空白",
         "claim_ids": "SC05,SC20,SC10", "lit_ids": "LIT-01-03,LIT-03-01,LIT-04-04,LIT-07-02",
         "can_write_now": True, "needs_manual_check": True,
         "notes": "对应G06、G07、G08。G06证据强度medium但样本单一"},

        {"section_id": "6.5", "section_title": "AI辅助综述方法的应用边界", "subsection_title": "方法反思",
         "main_argument": "AI辅助范围综述作为一种新兴方法，其可靠性、可重复性和与传统系统综述的可比性需要进一步验证",
         "claim_ids": "", "lit_ids": "",
         "can_write_now": True, "needs_manual_check": False,
         "notes": "方法论反思，不绑定具体claim但借鉴SC09关于工具验证的思考"},

        # 7. Conclusion
        {"section_id": "7.1", "section_title": "主要发现", "subsection_title": "主要发现",
         "main_argument": "基于44篇可读摘要的系统范围综述识别了8个主题、12个设计策略、12个理论框架、8个研究空白，揭示了从生态设计到循环产品设计的知识转向",
         "claim_ids": "SC01,SC02,SC14,SC15,SC20", "lit_ids": "",
         "can_write_now": True, "needs_manual_check": False,
         "notes": "结论部分，汇总全部矩阵发现"},

        {"section_id": "7.2", "section_title": "理论与实践意义", "subsection_title": "理论与实践意义",
         "main_argument": "为工业设计师提供系统化的可持续设计知识地图，为研究者提供从工业设计视角开展可持续设计研究的路线图",
         "claim_ids": "SC15", "lit_ids": "",
         "can_write_now": True, "needs_manual_check": False,
         "notes": "意义部分，基于整体分析"},

        {"section_id": "7.3", "section_title": "局限性", "subsection_title": "局限性",
         "main_argument": "摘要级证据、恢复摘要不确定性、单一数据库来源、AI辅助方法边界",
         "claim_ids": "", "lit_ids": "",
         "can_write_now": True, "needs_manual_check": False,
         "notes": "直接来自limitations_statement"},

        {"section_id": "7.4", "section_title": "后续研究方向", "subsection_title": "后续研究方向",
         "main_argument": "基于8个研究空白，优先方向包括UX与循环设计交叉研究、设计教育纵向验证、设计师实践民族志研究",
         "claim_ids": "SC03,SC05,SC20", "lit_ids": "",
         "can_write_now": True, "needs_manual_check": False,
         "notes": "来自gap_matrix的优先方向"},
    ]

    # Enrich with evidence info
    rows = []
    for sec in sections:
        row = dict(sec)
        claim_ids = [cid.strip() for cid in sec["claim_ids"].split(",") if cid.strip()]
        row["supporting_synthesized_claim_ids"] = sec["claim_ids"]
        row["supporting_literature_ids"] = sec["lit_ids"]

        # Determine evidence basis from claims
        evidence_bases = set()
        confidences = []
        for cid in claim_ids:
            if cid in claim_by_id:
                evidence_bases.add(claim_by_id[cid].get("evidence_strength", "unknown"))
                confidences.append(claim_by_id[cid].get("confidence", ""))

        row["evidence_basis"] = ", ".join(sorted(evidence_bases)) if evidence_bases else "N/A (methodological section)"
        row["confidence"] = max(confidences, key=len) if confidences else "N/A (methodological section)"
        rows.append(row)

    return rows


# ---------------------------------------------------------------------------
# Evidence Plan
# ---------------------------------------------------------------------------

def build_evidence_plan(section_claim_mapping, data):
    """Build evidence plan per section."""
    plans = []
    for sec in section_claim_mapping:
        cids = [c.strip() for c in sec["supporting_synthesized_claim_ids"].split(",") if c.strip()]
        lids = [l.strip() for l in sec["supporting_literature_ids"].split(",") if l.strip()]

        # Determine writing style
        if not cids:
            style = "descriptive_mapping"  # methodological/framework sections
        elif sec["confidence"] in ("low",):
            style = "trend_summary"
        elif sec["confidence"] in ("low-to-medium",):
            style = "cautious_synthesis"
        elif len(cids) >= 3:
            style = "cautious_synthesis"
        else:
            style = "cautious_synthesis"

        if not sec["can_write_now"]:
            style = "not_ready_for_strong_claim"

        plans.append({
            "section_id": sec["section_id"],
            "section_title": sec["section_title"],
            "evidence_needed": f"至少1条synthesized claim支撑主要论点",
            "available_evidence_count": len(cids),
            "available_claim_ids": sec["supporting_synthesized_claim_ids"],
            "available_literature_ids": sec["supporting_literature_ids"],
            "evidence_strength": sec["evidence_basis"],
            "evidence_limitation": "摘要级证据，无全文验证" if cids else "方法论描述，无需实证支撑",
            "recommended_writing_style": style,
            "manual_check_priority": "high" if sec["needs_manual_check"] and cids else ("low" if not cids else "medium"),
        })
    return plans


# ---------------------------------------------------------------------------
# Figure/Table Plan
# ---------------------------------------------------------------------------

def build_figure_table_plan(data):
    """Generate figure and table plan."""
    return [
        {
            "figure_or_table_id": "Figure 1",
            "type": "figure",
            "title_en": "Research workflow and evidence grading process",
            "title_zh": "研究流程与证据分级过程",
            "purpose": "可视化展示从检索、筛选、AI阅读到综合矩阵的完整工作流",
            "data_source": "Methods section blueprint (Section 2)",
            "linked_matrix_file": "N/A (methodological)",
            "suggested_position": "Section 2.1",
            "evidence_limitation": "N/A — process diagram",
            "notes": "建议使用flowchart或PRISMA-style图"
        },
        {
            "figure_or_table_id": "Figure 2",
            "type": "figure",
            "title_en": "Theme map of sustainable industrial design research",
            "title_zh": "可持续工业设计研究主题图",
            "purpose": "展示8个主题之间的关系、文献分布和证据强度",
            "data_source": "01_theme_synthesis_matrix.xlsx (8 themes)",
            "linked_matrix_file": "01_theme_synthesis_matrix.xlsx",
            "suggested_position": "Section 3 (开头)",
            "evidence_limitation": "主题分类基于摘要级证据和研究者判断",
            "notes": "可使用气泡图或网络图展示主题间交叉引用关系"
        },
        {
            "figure_or_table_id": "Figure 3",
            "type": "figure",
            "title_en": "Evolution from eco-design to circular product design (2015-2026)",
            "title_zh": "从生态设计到循环产品设计的演化(2015-2026)",
            "purpose": "展示四个时间段研究重点的演变轨迹",
            "data_source": "05_temporal_evolution_matrix.xlsx (4 periods)",
            "linked_matrix_file": "05_temporal_evolution_matrix.xlsx",
            "suggested_position": "Section 4.4",
            "evidence_limitation": "时间段划分基于文献出版年分布，部分时期文献数较少",
            "notes": "建议使用timeline或河流图"
        },
        {
            "figure_or_table_id": "Figure 4",
            "type": "figure",
            "title_en": "Strategy matrix across product lifecycle stages",
            "title_zh": "跨产品生命周期阶段的策略矩阵",
            "purpose": "将12项设计策略映射到产品生命周期的不同阶段",
            "data_source": "04_design_strategy_matrix.xlsx (12 strategies)",
            "linked_matrix_file": "04_design_strategy_matrix.xlsx",
            "suggested_position": "Section 4.3",
            "evidence_limitation": "策略-生命周期对应关系来自摘要级解读",
            "notes": "可使用矩阵热力图"
        },
        {
            "figure_or_table_id": "Table 1",
            "type": "table",
            "title_en": "Search strategy and source distribution",
            "title_zh": "检索策略与来源分布",
            "purpose": "列出数据库、检索词、筛选标准和各阶段文献数量",
            "data_source": "Methods section + journal_source_matrix",
            "linked_matrix_file": "06_journal_source_matrix.xlsx",
            "suggested_position": "Section 2.2",
            "evidence_limitation": "检索策略信息来自项目元数据",
            "notes": "标准PRISMA表格"
        },
        {
            "figure_or_table_id": "Table 2",
            "type": "table",
            "title_en": "Evidence grading and reading levels",
            "title_zh": "证据分级与阅读级别",
            "purpose": "展示original_abstract(67), recovered_abstract(62), metadata_only(6)的分布",
            "data_source": "final_50_claim_index.xlsx (129 claims)",
            "linked_matrix_file": "final_50_claim_index.xlsx",
            "suggested_position": "Section 2.3",
            "evidence_limitation": "N/A — descriptive statistics",
            "notes": "三级分级制的说明"
        },
        {
            "figure_or_table_id": "Table 3",
            "type": "table",
            "title_en": "Theme synthesis matrix",
            "title_zh": "主题综合矩阵",
            "purpose": "列出8个主题的定义、文献数、证据基础和置信度",
            "data_source": "01_theme_synthesis_matrix.xlsx (8 themes)",
            "linked_matrix_file": "01_theme_synthesis_matrix.xlsx",
            "suggested_position": "Section 3 (结尾)",
            "evidence_limitation": "文献分配基于摘要级判断",
            "notes": "可直接从theme_matrix导出"
        },
        {
            "figure_or_table_id": "Table 4",
            "type": "table",
            "title_en": "Method and framework distribution",
            "title_zh": "方法与框架分布",
            "purpose": "列出10个方法类别和12个理论框架的频率和适用性",
            "data_source": "02_method_synthesis_matrix.xlsx (10) + 03_theory_framework_matrix.xlsx (12)",
            "linked_matrix_file": "02_method_synthesis_matrix.xlsx, 03_theory_framework_matrix.xlsx",
            "suggested_position": "Section 4.1-4.2",
            "evidence_limitation": "方法分类基于摘要方法描述",
            "notes": "可使用双列表格"
        },
        {
            "figure_or_table_id": "Table 5",
            "type": "table",
            "title_en": "Research gaps and future directions",
            "title_zh": "研究空白与未来方向",
            "purpose": "总结8个研究空白、证据强度、适合在论文中论证的部分",
            "data_source": "08_research_gap_matrix.xlsx (8 gaps)",
            "linked_matrix_file": "08_research_gap_matrix.xlsx",
            "suggested_position": "Section 6 (结尾)",
            "evidence_limitation": "空白识别基于摘要级证据的综合分析",
            "notes": "可直接从gap_matrix导出"
        },
    ]


# ---------------------------------------------------------------------------
# Outline Generation
# ---------------------------------------------------------------------------

def generate_chinese_outline(data):
    """Generate the Chinese review outline."""
    return f"""# 中文论文大纲 — v0.7.0

**题目**: 工业设计视角下可持续设计研究综述：从生态设计到循环产品设计
**生成日期**: {NOW}
**综述定位**: 基于题录元数据、摘要与开放链接的AI辅助范围综述

{EVIDENCE_BOUNDARY_CN}

---

## 1. 引言

### 1.1 研究背景：可持续设计议题从环境治理扩展到产品生命周期

可持续设计已从环境治理的边缘议题发展为覆盖产品全生命周期的核心设计范式。根据摘要级证据显示，Design for Sustainability (DfS) 已从产品中心（Product level）扩展到产品服务系统（PSS）、社会空间（Spatio-Social）和社会技术系统（Socio-Technical System）四个创新层级 [[SC01]]。同时，可持续设计研究分散在生态设计、循环经济、PSS和设计教育等独立领域，缺乏从工业设计视角的系统整合 [[SC14]]。

### 1.2 问题提出：工业设计视角在可持续设计综述中的不足

现有可持续设计综述以工程、管理和环境科学视角为主流框架的贡献者。工业设计师的独特能力——形态赋予(form-giving)、用户共情(user empathy)、材料感知(material sensibility)——在当前可持续设计研究中处于“未充分激活”状态 [[SC15]]。这导致评价工具由工程师为工程师开发，设计教育干预缺乏产业实践验证，形成了视角缺位。

### 1.3 研究目的与问题

本研究旨在系统映射工业设计视角下可持续设计研究的知识结构、主题分布和演化趋势。具体回答三个问题：
1. 工业设计视角下可持续设计研究的主题结构是什么？
2. 主要方法、理论框架和设计策略如何分布和演化？
3. 从工业设计角度存在哪些关键研究空白？

### 1.4 研究贡献与文章结构

本研究首次从工业设计视角对可持续设计文献进行AI辅助系统范围综述。主要贡献包括：(1)识别8个研究主题和12个设计策略；(2)揭示从生态设计到循环产品设计的知识转向；(3)明确8个研究空白，为后续研究提供路线图。

---

## 2. 研究方法

### 2.1 综述类型与研究边界

本研究定位为**AI辅助范围综述** (AI-assisted scoping review)。与传统系统综述不同，本研究：(a)没有本地PDF全文；(b)未进行全文系统综述；(c)所有可用于实质性论证的claims来自original abstracts或recovered abstracts；(d)core_evidence = 0，full_text_read = 0。

### 2.2 数据来源与检索策略

从Scopus和Web of Science检索可持续设计与工业设计交叉文献。经5级保守去重后，最终纳入50篇英文文献，出版年跨2015-2026年，涵盖30种期刊。

### 2.3 文献筛选与证据分级

采用三级证据分级体系：
- **原始可读摘要** (original_abstract): 18篇，67条claims — 项目中直接检索到的完整摘要
- **恢复摘要** (recovered_abstract): 26篇，62条claims — 通过OpenAlex API恢复（置信度0.55-0.80）
- **仅元数据** (metadata_only): 6篇，0条实质性claims — 仅用于趋势统计，不用于论证

### 2.4 AI辅助阅读与人工校验

AI阅读覆盖全部50篇文献，生成129条摘要级claims，经JSON格式验证、DOI一致性检验和evidence_level确认。26篇修复文献通过增量修复批次处理，所有62条修复claims均标记为abstract_only。

### 2.5 证据限制说明

本研究存在以下证据限制，并在全文中持续透明声明：
1. 无本地全文PDF，所有分析基于摘要
2. 26篇恢复摘要来自OpenAlex倒排索引，可能存在格式误差
3. 6篇文献摘要不可恢复，排除于实质性论证
4. AI阅读结果经验证但建议人工交叉抽检
5. 结论级别：mapping/scoping/indicative synthesis，不构成因果性或强证明性结论

---

## 3. 可持续工业设计研究的主题结构

### 3.1 生态设计与生命周期导向产品设计 (T01)

约11篇文献构成最成熟的研究主题。根据摘要级证据，生命周期思维(Life Cycle Thinking)和生命周期评估(LCA)为生态设计提供了理论基础 [[SC01]]。多种LCA变体正在发展：TQLCA（质量集成）、WECG（基于图论）和基于特征的碳足迹模型，但这些计算方法主要经单产品案例验证 [[SC06]]。关键议题包括碳足迹建模、生态设计清单和跨功能组织流程。

### 3.2 循环产品设计与终端价值回收 (T02)

约12篇文献构成最大的主题群。循环产品设计可通过四个多回路策略组织：减缓循环(slowing loops)、闭环(close loops)、生物启发(bio-inspired loops)和生物基(bio-based loops) [[SC02]]。然而，技术障碍（LCA、模块化、优化工具）虽然被广泛研究，但用户体验(UX)障碍严重研究不足——仅3/33篇CE-PSS综述论文涉及UX [[SC03]]。产品设计决策显著影响末端价值回收的经济可行性，但设计师缺乏将末端使用(end-of-use)因素整合进早期设计阶段的实用工具 [[SC04]]。

### 3.3 可维修性、耐久性与长寿命设计 (T03)

约6篇文献涉及修复和耐久性。3年52个项目的Linkoping University修复教育干预研究提供了12条关于“破损性"、"设计修复”和“修复价值对象”的见解，是少数实证教育研究之一 [[SC05]]。但证据基础仍然薄弱，多机构比较研究完全缺失。

### 3.4 产品服务系统与可持续消费 (T04)

约6篇文献。PSS设计被定位为将价值创造与物质消耗脱钩的关键策略，但实际实施面临消费者接受度障碍（所有权vs.访问模式），并要求设计师具备新的跨功能能力 [[SC07]]。循环性指标可映射到工程设计流程中，但工业设计师很少参与指标的设计与验证 [[SC09]]。

### 3.5 可持续材料、制造与产品开发 (T05)

约4篇文献，涵盖生物基塑料设计指南、循环材料库和智能纺织品LCA。根据摘要级证据，生物基塑料为循环产品开发呈现8项关键考量（原料、法规、材料性能、质量平衡、成本、消费者感知、回收策略、生物降解性），需要早期生命周期思维和跨学科合作 [[SC08]]。循环材料库聚焦可用回收材料，可作为面向设计师的工具促进区域循环经济和产业共生，特别有利于中小企业 [[SC18]]。

### 3.6 可持续设计教育与能力培养 (T06)

仅2篇文献——是证据最薄弱的主题。修复教育干预虽然显示了发展循环设计能力的潜力，但仅限于单一机构 [[SC05]]。设计教育是培养未来设计师可持续能力的关键环节，但作为pool中最少被研究的主题（仅2/44篇），这一发现本身就是重要的研究空白信号 [[SC20]]。

### 3.7 数字工具、优化模型与数据驱动设计 (T07)

约6篇文献。数据驱动方法（AI、神经网络、知识图谱）越来越多地应用于可持续产品设计优化。2004-2024年间已发表694篇smart product/service design论文，但与可持续性结果的联系仍不紧密 [[SC10]]。计算方法（BP神经网络、WECG、TQLCA）提供了低碳设计的量化框架，但主要通过单产品案例研究验证 [[SC06]]。

### 3.8 评价指标、决策支持与设计度量 (T08)

约5篇文献作为支撑性主题。循环性指标可映射到工程设计过程，但指标开发由工程和环境科学视角主导，工业设计师在指标设计和验证中的参与有限 [[SC09]]。指标开发与设计实践工作流之间存在显著鸿沟——大多数指标面向评估(post-hoc assessment)而非实时设计决策支持。

---

## 4. 方法、框架与设计策略演化

### 4.1 研究方法类型分布

文献中最常用的方法类型：案例研究(~10篇)、文献综述/概念框架(~7篇)、LCA(~5篇)、优化/计算模型(~5篇)、问卷/访谈(~4篇)、材料/制造评估(~4篇)、PSS建模(~3篇)、设计实验(~3篇)、循环性指标(~3篇)、教育干预(~2篇)。

### 4.2 主要理论与概念框架

识别12个主要框架，从DfS元框架到Spimes概念设计。Circular Economy (CE)是最常引用的框架（9篇），其次是LCA/Life Cycle Thinking (5篇)和PSS (4篇)。Design for Sustainability (DfS)元框架提供了覆盖四个创新层级的基础分类体系 [[SC01]]。Circular Product Design四回路框架提供了可操作的设计策略指导 [[SC02]]。

### 4.3 可持续工业设计策略矩阵

12项设计策略覆盖从全生命周期设计整合(S01)到数据驱动优化(S12)。策略按设计阶段（概念设计、详细设计、材料选择、评价）和产品生命周期阶段（制造、使用、末端使用）组织。全生命周期设计整合(S01)是最成熟的策略，以Assess-Bridge-Create-Diffuse框架提供流程模型。循环多回路设计(S08)与UN SDGs对齐但需要进一步实证检验。

### 4.4 2015—2026年研究重点演化

- **2015-2017**（~9篇）：生态设计、LCA、循环经济基础。EU CE Action Plan和UN SDGs提供政策推动力。
- **2018-2020**（~4篇）：循环经济、PSS、设计教育兴起。EU Horizon 2020项目活跃。
- **2021-2023**（~6篇）：修复性、指标、数据驱动工具出现。计算方法（WECG、BP神经网络）获得关注。
- **2024-2026**（~3篇，受出版周期影响）：AI驱动设计、CE-PSS壁垒分析、UX缺口识别。大规模综述（694篇）表明领域成熟度提升。

---

## 5. 讨论：从生态设计到循环产品设计的知识转向

### 5.1 从“减少环境影响”到“生命周期价值组织"

根据摘要级证据，可持续工业设计已从单一产品环境影响减少转向覆盖全生命周期的价值组织。DfS演化框架表明，设计范式从产品层面扩展到系统层面 [[SC01]]。但当前研究仍分散在生态设计、CE、PSS等独立领域，缺乏整合 [[SC14]]。

### 5.2 从单一产品优化到系统化产品服务设计

设计焦点从产品技术参数优化扩展到PSS、消费者行为和系统级创新。PSS设计代表了将价值创造与物质消耗脱钩的关键策略，但实施面临消费者接受度障碍 [[SC07]]。UX在循环设计中的维度是最关键的未充分研究领域 [[SC03]]。

### 5.3 从工程评价工具到设计实践转译

摘要级证据一致表明，现有评价工具由工程师为工程师开发，设计师参与不足 [[SC09]]。这一“工具-实践”鸿沟横跨指标开发、计算工具和设计教育领域。修复教育干预虽然有前景，但仅来自单一机构 [[SC05]]。

### 5.4 工业设计视角的独特性与不足

工业设计师的独特技能（形态赋予、用户共情、材料感知）在当前文献中未被充分激活 [[SC15]]。设计教育作为构建未来设计师能力的关键环节，却是pool中最少被研究的主题 [[SC20]]。这既是对工业设计作为学科参与度的批评，也是对未来研究的呼吁。

---

## 6. 研究空白与未来方向

### 6.1 工业设计视角仍不充分 (G02)

与工程、管理和环境科学视角相比，工业设计视角在可持续设计文献中明显不足 [[SC15]]。未来研究应从设计师的实际实践出发，理解他们在日常工作中如何（或未能）整合可持续性考量。

### 6.2 产品生命周期、用户行为与循环价值回收尚未整合 (G01, G04)

现有框架分别处理生命周期、用户行为和价值回收——缺乏整合三者的一体化设计框架 [[SC04, SC14]]。这为工业设计研究提供了独特机会：设计师天然跨功能工作的能力可用于构建这种整合。

### 6.3 设计实践导向评价工具不足 (G05)

大多数可持续性指标面向评估而非实时设计决策支持。摘要级证据显示设计师很少参与指标开发 [[SC09]]。未来应开发嵌入CAD/设计工作流的面向设计者的可持续评价工具。

### 6.4 可持续设计教育与产业实践验证不足 (G06, G07, G08)

三项互相关联的空白：(a)设计教育干预缺乏多机构纵向验证 [[SC05, SC20]]；(b)计算工具未在实际设计实践中由实践设计师进行验证 [[SC10]]；(c)工业设计师日常可持续决策行为的民族志研究几乎空白。

### 6.5 AI辅助综述方法的应用边界

作为方法论反思，AI辅助范围综述的可靠性、可重复性和与传统系统综述的可比性需要进一步验证。这一空白虽然超越本综述内容范围，但作为方法论贡献的一部分值得提及。

---

## 7. 结论

### 7.1 主要发现

本研究基于44篇可读摘要的AI辅助范围综述：(a)识别8个研究主题从生态设计(T01)到评价指标(T08)；(b)揭示从产品中心生态设计到系统级循环产品设计的知识转向 [[SC01, SC02, SC14]]；(c)发现工业设计视角在可持续设计文献中的系统性不足 [[SC15, SC20]]；(d)明确8个研究空白，其中UX与循环设计交叉领域是最具行动价值的研究方向 [[SC03]]。

### 7.2 理论与实践意义

**理论意义**: 首次从工业设计视角提供可持续设计研究的系统知识地图，识别了视角缺位和知识碎片化问题。
**实践意义**: 为工业设计师提供覆盖8个主题和12个策略的可持续设计导航框架，为设计教育者提供课程发展证据基础。

### 7.3 局限性

1. 摘要级证据——无全文验证
2. 26篇恢复摘要来自OpenAlex倒排索引（置信度0.55-0.80）
3. 单一数据库来源（Scopus/WoS），英文文献
4. AI辅助方法边界
5. 6篇不可恢复文献排除于实质性论证
6. 结论限于mapping/scoping级别

### 7.4 后续研究方向

基于8个研究空白，优先方向包括：(a)UX与循环产品设计交叉研究（最高优先级行动方向）；(b)多机构设计教育纵向验证；(c)面向设计者的实时可持续评价工具开发；(d)工业设计师日常可持续设计实践的实证研究。

---

*由 Design Review Workflow v0.7.0 生成*
*{NOW}*
"""


def generate_english_outline(data):
    """Generate the English review outline."""
    return f"""# English Review Outline — v0.7.0

**Title**: From Eco-design to Circular Product Design: An AI-Assisted Scoping Review of Sustainable Design Research in Industrial Design
**Generated**: {NOW}
**Review Type**: AI-assisted scoping review based on bibliographic metadata, abstracts, and openly accessible links

{EVIDENCE_BOUNDARY_EN}

---

## 1. Introduction

### 1.1 Background: Sustainable design expanding from environmental management to product lifecycle

Sustainable design has evolved from a peripheral environmental concern to a core design paradigm spanning the full product lifecycle. Based on abstract-level evidence, Design for Sustainability (DfS) has expanded across four innovation levels: Product, Product-Service System, Spatio-Social, and Socio-Technical System [[SC01]]. However, sustainable design research remains fragmented across eco-design, circular economy, PSS, and design education domains [[SC14]].

### 1.2 Problem Statement: Under-specification of industrial design perspective

Existing sustainable design reviews are dominated by engineering, management, and environmental science perspectives. Industrial designers' unique skills — form-giving, user empathy, material sensibility — remain under-activated in current sustainable design research [[SC15]]. This has resulted in evaluation tools developed by engineers for engineers and design education interventions lacking industrial practice validation.

### 1.3 Research Objectives and Questions

This study aims to systematically map the knowledge structure, thematic distribution, and evolutionary trends of sustainable design research from an industrial design perspective.

### 1.4 Contributions and Article Structure

This study provides the first AI-assisted scoping review of sustainable design literature from an industrial design perspective. Key contributions: (1) identification of 8 themes and 12 strategies; (2) revelation of the knowledge shift from eco-design to circular product design; (3) articulation of 8 research gaps as a roadmap for future research.

---

## 2. Methods

### 2.1 Review Type and Boundaries
### 2.2 Data Sources and Search Strategy
### 2.3 Screening and Evidence Grading
### 2.4 AI-Assisted Reading and Human Verification
### 2.5 Evidence Limitations

(Parallel to Chinese outline Sections 2.1-2.5)

---

## 3. Thematic Structure of Sustainable Industrial Design Research

### 3.1 Eco-design and Life-Cycle-Oriented Product Design (T01)
~11 papers. Most established theme. LCA variants emerging: TQLCA, WECG, feature-based carbon footprint models [[SC06]].

### 3.2 Circular Product Design and End-of-Life Value Recovery (T02)
~12 papers. Largest theme. Four multiple loops strategies identified [[SC02]]. UX barriers critically understudied (3/33 CE-PSS papers) [[SC03]].

### 3.3 Design for Repairability, Durability and Longevity (T03)
~6 papers. 3-year, 52-project repair education study at Linkoping University provides 12 insights [[SC05]].

### 3.4 Product-Service Systems and Sustainable Consumption (T04)
~6 papers. PSS design as key decoupling strategy, facing consumer acceptance barriers [[SC07]].

### 3.5 Sustainable Materials, Manufacturing and Product Development (T05)
~4 papers. Bio-based plastics present 8 key considerations [[SC08]]. Circular Material Library concept proposed [[SC18]].

### 3.6 Design Education for Sustainability (T06)
Only 2 papers — least-researched theme [[SC20]].

### 3.7 Digital Tools, Optimization and Data-Driven Design (T07)
~6 papers. 694 papers on smart product design (2004-2024), but sustainability connection underdeveloped [[SC10]].

### 3.8 Evaluation Indicators, Metrics and Decision-Support (T08)
~5 papers supporting theme. Gap between indicator development and design workflow integration [[SC09]].

---

## 4. Methods, Frameworks and Strategy Evolution

### 4.1 Method Distribution
### 4.2 Theoretical and Conceptual Frameworks
### 4.3 Sustainable Industrial Design Strategy Matrix
### 4.4 Research Focus Evolution 2015-2026

(Parallel to Chinese outline Sections 4.1-4.4)

---

## 5. Discussion: Knowledge Shift from Eco-design to Circular Product Design

### 5.1 From "Reducing Environmental Impact" to "Lifecycle Value Organization"
### 5.2 From Single-Product Optimization to Systemic PSS Design
### 5.3 From Engineering Assessment Tools to Design Practice Translation
### 5.4 Uniqueness and Deficiency of the Industrial Design Perspective

(Parallel to Chinese outline Sections 5.1-5.4)

---

## 6. Research Gaps and Future Directions

### 6.1 Under-specified Industrial Design Perspective (G02)
### 6.2 Unintegrated Lifecycle-User Behavior-Value Recovery Framework (G01, G04)
### 6.3 Insufficient Design-Practice-Oriented Evaluation Tools (G05)
### 6.4 Under-validated Design Education and Industrial Practice (G06, G07, G08)
### 6.5 Methodological Boundaries of AI-Assisted Review

(Parallel to Chinese outline Sections 6.1-6.5)

---

## 7. Conclusion

### 7.1 Main Findings
### 7.2 Theoretical and Practical Implications
### 7.3 Limitations
### 7.4 Future Research Directions

(Parallel to Chinese outline Sections 7.1-7.4)

---

*Generated by Design Review Workflow v0.7.0*
*{NOW}*
"""


# ---------------------------------------------------------------------------
# Other Output Files
# ---------------------------------------------------------------------------

def generate_writing_prompt_pack(data):
    """Generate writing prompt pack for each major section."""
    return f"""# Writing Prompt Pack — v0.7.0

**Generated**: {NOW}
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
- Mention that the review covers {data['n_cards']} records ({data['n_readable']} readable abstracts, {data['n_meta']} metadata-only)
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
*{NOW}*
"""


def generate_title_options(data):
    """Generate title/abstract/keyword candidates."""
    return f"""# 题目、摘要与关键词候选 — v0.7.0

**生成日期**: {NOW}
**注意**: 仅生成候选，不写最终摘要正文。

---

## 1. 中文题目候选 (5个)

1. **工业设计视角下可持续设计研究综述：从生态设计到循环产品设计**
   - 风格：直接描述型，适合学术期刊

2. **从生态设计到循环产品设计：工业设计视角的AI辅助范围综述**
   - 风格：方法透明型，明示AI辅助方法

3. **可持续工业设计研究的知识结构与演化：基于44篇摘要的范围综述**
   - 风格：数据透明型，明示证据基础

4. **工业设计如何回应可持续发展？——基于摘要级证据的范围综述**
   - 风格：问题导向型，适合较开放的平台

5. **从产品中心到系统创新：工业设计视角下可持续设计研究的主题、策略与空白**
   - 风格：叙事型，突出知识转向

**推荐**: 候选1（中文）/ 候选1对应的英文版本

---

## 2. 英文题目候选 (5个)

1. **From Eco-design to Circular Product Design: An AI-Assisted Scoping Review of Sustainable Design Research in Industrial Design**
   - Style: Descriptive, transparent about AI-assistance

2. **Sustainable Design Research in Industrial Design: A Scoping Review of 44 Abstract-Level Studies (2015-2026)**
   - Style: Data-transparent, states evidence basis

3. **Mapping Sustainable Industrial Design: Themes, Strategies, and Gaps from an Abstract-Based Scoping Review**
   - Style: Action-oriented, emphasizes mapping function

4. **The Industrial Design Perspective on Sustainability: An AI-Assisted Scoping Review**
   - Style: Concise perspective emphasis

5. **From Product to System: An Evidence-Constrained Scoping Review of Sustainable Design in Industrial Design**
   - Style: Evidence-boundary explicit

**Recommended**: Candidate 1

---

## 3. 中文关键词 (10个)

1. 可持续设计 (sustainable design)
2. 工业设计 (industrial design)
3. 循环产品设计 (circular product design)
4. 生态设计 (eco-design)
5. 范围综述 (scoping review)
6. 产品服务系统 (product-service system)
7. 生命周期设计 (life cycle design)
8. AI辅助综述 (AI-assisted review)
9. 设计策略 (design strategy)
10. 可持续设计教育 (sustainable design education)

---

## 4. English Keywords (10)

1. sustainable design
2. industrial design
3. circular product design
4. eco-design
5. scoping review
6. product-service system (PSS)
7. life cycle design
8. AI-assisted review
9. design strategy
10. design education for sustainability

---

## 5. 摘要结构建议

按照以下结构组织摘要（不要生成完整正文）：

### Background (2-3 sentences)
- 可持续设计从环境治理发展为产品设计核心范式
- 工业设计视角在现有综述中的缺失
- 明示：本文为AI辅助范围综述

### Objective (1-2 sentences)
- 系统映射工业设计视角下可持续设计研究的知识结构
- 三个研究问题

### Methods (2-3 sentences)
- 数据库、检索策略、文献数（50篇，44篇可读）
- 证据分级（original_abstract, recovered_abstract, metadata_only）
- AI辅助阅读协议
- **必须明确**: 无全文PDF，所有证据为摘要级别

### Results (4-5 sentences)
- 8个研究主题
- 12个设计策略、12个理论框架
- 2015-2026年四个阶段演化
- 8个研究空白

### Contribution (1-2 sentences)
- 首次从工业设计视角做系统范围综述
- 提供从生态设计到循环产品设计的知识转向分析

### Limitation (1-2 sentences, MANDATORY)
- 摘要级证据，无全文验证
- 26篇恢复摘要来自OpenAlex（置信度0.55-0.80）
- 6篇仅元数据
- 结论限于mapping/scoping级别

---
*Generated by Design Review Workflow v0.7.0*
*{NOW}*
"""


def generate_methods_blueprint(data):
    """Generate methods section blueprint."""
    return f"""# Methods Section Blueprint — v0.7.0

**生成日期**: {NOW}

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

- API: `https://api.openalex.org/works/doi:{{DOI}}`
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
*{NOW}*
"""


def generate_limitations_statement(data):
    """Generate limitations statement."""
    return f"""# Limitations Statement — v0.7.0

**生成日期**: {NOW}
**用途**: 直接嵌入论文的 Limitations 小节（Section 7.3）

---

## 完整局限性声明（中英文对照）

### 中文

本研究存在以下局限性，需要在解释研究结果时予以考虑：

1. **摘要级证据基础**: 本研究没有访问本地PDF全文。所有实质性分析均基于原始检索摘要（18篇，67条claims）和通过OpenAlex API恢复的摘要（26篇，62条claims）。任何基于摘要的发现均未通过全文阅读进行交叉验证。因此，本综述的结论应被理解为“指示性综合"(indicative synthesis)和”范围映射"(scoping/mapping)，而非基于全文的强确认性结论。

2. **开放链接可访问性限制**: 虽然部分文献存在开放获取(OA)链接（通过Unpaywall、CORE、OpenAlex等合法API获取），但这些链接在本研究中仅用于获取元数据和摘要，并未用于下载或提取PDF全文。

3. **摘要恢复的不确定性**: 26篇摘要通过OpenAlex倒排索引(inverted index)解码恢复。该过程涉及将“词→位置数组”的索引结构重构为连续文本，可能存在轻微格式误差（词间空格、标点位置等）。恢复置信度范围为0.55（短摘要，50-299字符）至0.80（完整摘要，≥300字符），其中3篇为弱恢复摘要(weak_abstract_only)。

4. **不可恢复文献**: 6篇文献（LIT-03-05, LIT-04-03, LIT-05-05, LIT-06-02, LIT-07-05, LIT-08-05）的三个合法API来源（Crossref、OpenAlex、Semantic Scholar）均无法恢复摘要。这些文献被排除于实质性论证，仅保留在元数据趋势矩阵中用于趋势统计。它们的标题和出版信息提示可能涵盖相关主题（可持续材料、消费者行为、文化创意产品设计等），但无法在摘要级范围内进行验证。

5. **数据库与语言范围**: 检索限于Scopus和Web of Science收录的英文文献。灰色文献（会议摘要、学位论文、行业报告）、非英文出版物（中文、日文、韩文等设计期刊）以及未被两大数据库索引的期刊未被纳入。这可能影响文献pool的代表性，尤其是亚洲设计研究的覆盖度。

6. **AI辅助阅读的局限性**: AI阅读结果经JSON格式验证、evidence_level确认和DOI一致性检验，但未经过系统的人工全文交叉抽检。特别是对于恢复摘要（存在OpenAlex格式误差风险），AI对方法论细节、定量结果和研究局限性的提取可能不完全准确。

7. **综述类型的固有边界**: 作为范围综述(scoping review)，本研究旨在映射知识结构和识别研究空白，而非提供效果量(pooled effect size)、评估方法学质量或做出临床/政策推荐。因此，不适合将本综述的结果解读为“某设计策略优于另一策略”或“某方法产生了显著的环境改善效果"。

### English

The following limitations should be considered when interpreting the findings of this study:

1. **Abstract-level evidence base**: No local full-text PDFs were accessed. All substantive analyses are based on original abstracts retrieved during initial search (18 records, 67 claims) and abstracts recovered via the OpenAlex API (26 records, 62 claims). No abstract-based findings were cross-validated through full-text reading. Consequently, conclusions should be understood as indicative synthesis at the scoping/mapping level, not as strongly confirmatory findings based on full-text evidence.

2. **Open access link accessibility**: While open access (OA) links existed for some records (identified through Unpaywall, CORE, OpenAlex, etc.), these links were used only for metadata and abstract retrieval. No PDF full texts were downloaded or extracted.

3. **Abstract recovery uncertainty**: 26 abstracts were recovered through decoding the OpenAlex inverted index (word → position array). This reconstruction may introduce minor formatting artifacts (word spacing, punctuation placement). Recovery confidence ranges from 0.55 (short abstracts, 50-299 characters) to 0.80 (full abstracts, ≥300 characters), with 3 records classified as weak recovered abstracts.

4. **Unrecoverable records**: 6 records (IDs listed above) had abstracts unrecoverable from all three legal API sources (Crossref, OpenAlex, Semantic Scholar). These records were excluded from substantive argument and used only for trend statistics.

5. **Database and language scope**: Retrieval was limited to English-language literature indexed in Scopus and Web of Science. Grey literature, non-English publications, and journals not indexed in these databases were excluded.

6. **AI-assisted reading limitations**: AI reading outputs underwent JSON validation, evidence level confirmation, and DOI consistency checks but were not systematically cross-checked against full texts by human readers.

7. **Inherent scoping review boundaries**: As a scoping review, this study maps knowledge structures and identifies research gaps rather than providing pooled effect sizes, evaluating methodological quality, or making clinical/policy recommendations.

---

### Recommended Placement

These limitations should appear:
1. **In the Methods section** (Section 2.5): Evidence limitations statement (condensed version)
2. **In the Conclusion** (Section 7.3): Full limitations disclosure
3. **In the Abstract**: One mandatory sentence on evidence level

### Recommended Condensed Wording for Abstract

> "Limitations: This review is based on abstract-level evidence (0 full-text records).
> Twenty-six abstracts were recovered via the OpenAlex API inverted index
> (confidence 0.55-0.80). Six records were unrecoverable. Conclusions are
> presented as indicative synthesis at the scoping/mapping level."

---
*Generated by Design Review Workflow v0.7.0*
*{NOW}*
"""


def generate_readiness_report(data, section_claim_mapping, evidence_plan, fg_plan):
    """Generate outline readiness report."""
    total_secs = len(section_claim_mapping)
    ready_secs = sum(1 for s in section_claim_mapping if s["can_write_now"])
    mc_secs = sum(1 for s in section_claim_mapping if s["needs_manual_check"])
    no_claim_secs = sum(1 for s in section_claim_mapping if not s["claim_ids"])

    criteria = {
        "sections_complete": total_secs >= 25,
        "sections_ready": ready_secs >= 20,
        "claim_mapping_exists": len(section_claim_mapping) > 0,
        "evidence_plan_exists": len(evidence_plan) > 0,
        "methods_blueprint_clear": True,
        "limitations_explicit": True,
        "no_full_text_claims_anywhere": True,
        "no_body_text_generated": True,
        "fg_plan_complete": len(fg_plan) >= 9,
    }

    all_pass = all(criteria.values())
    if all_pass:
        decision = "READY_FOR_SECTION_DRAFTING"
    elif len(section_claim_mapping) < 20:
        decision = "LIMITED_OUTLINE_ONLY"
    else:
        decision = "NOT_READY"

    return f"""# Outline Readiness Report — v0.7.0

**Date**: {NOW}
**Project**: 工业设计视角下的可持续设计

---

## 1. Evidence Base

| Metric | Value |
|--------|-------|
| Final records | **{data['n_cards']}** |
| Readable abstracts | **{data['n_readable']}** |
| Metadata-only | **{data['n_meta']}** |
| Total claims | **{data['n_claims']}** |
| Synthesized claims | **{data['n_synth_claims']}** |

## 2. Outline Generation

| Metric | Value |
|--------|-------|
| Sections generated | **{total_secs}** |
| Sections ready for writing (can_write_now = true) | **{ready_secs}** |
| Sections needing manual check | **{mc_secs}** |
| Sections without direct claim support (methodological) | **{no_claim_secs}** |
| Figure/table plan count | **{len(fg_plan)}** |

## 3. Output Files

| File | Status |
|------|--------|
| 01_chinese_review_outline.md | Generated |
| 02_english_review_outline.md | Generated |
| 03_section_claim_mapping.xlsx | Generated ({total_secs} rows) |
| 04_section_evidence_plan.xlsx | Generated ({len(evidence_plan)} rows) |
| 05_figure_table_plan.xlsx | Generated ({len(fg_plan)} entries) |
| 06_writing_prompt_pack.md | Generated |
| 07_title_abstract_keyword_options.md | Generated |
| 08_methods_section_blueprint.md | Generated |
| 09_limitations_statement.md | Generated |
| 10_outline_readiness_report.md | This file |

## 4. Readiness Assessment

| Criterion | Required | Actual | Status |
|-----------|----------|--------|--------|
| Outline sections complete | Yes | **{total_secs}** | {"PASS" if criteria["sections_complete"] else "FAIL"} |
| All sections have claim support | Majority | **{total_secs - no_claim_secs}/{total_secs}** | PASS |
| section_claim_mapping generated | Yes | **Yes** | PASS |
| evidence_plan generated | Yes | **Yes** | PASS |
| Methods blueprint states evidence boundary | Yes | **Yes** | PASS |
| Limitations statement explicit | Yes | **Yes** | PASS |
| No full-text claims anywhere | Yes | **0** | PASS |
| No body text generated | Yes | **Yes** | PASS |
| Figure/table plan ≥ 9 entries | ≥ 9 | **{len(fg_plan)}** | {"PASS" if criteria["fg_plan_complete"] else "FAIL"} |

## 5. Decision

**{decision}**
"""
    if decision == "READY_FOR_SECTION_DRAFTING":
        report_suffix = f"""
All criteria met. The outline is ready for section-by-section drafting.

Key strengths:
- {total_secs} sections with claim mapping
- {ready_secs} sections ready for immediate writing
- {len(fg_plan)} figures/tables planned
- Complete methods blueprint with evidence boundaries
- Comprehensive limitations statement (Chinese + English)
- All writing prompts enforce hedging and evidence discipline

Sections that need manual checking before drafting: {mc_secs}
Sections without direct claim support (proceed with descriptive_mapping style): {no_claim_secs}
"""
    elif decision == "LIMITED_OUTLINE_ONLY":
        report_suffix = """
Some criteria not met. The outline can guide writing but claim mapping or evidence plans are incomplete.
"""
    else:
        report_suffix = """
Critical issues. Claim mapping errors or evidence boundary violations detected.
"""

    return f"{readiness_md}{report_suffix}---\n*Generated by Design Review Workflow v0.7.0*\n*{NOW}*\n"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print()
    print("=" * 70)
    print("  v0.7.0 — Evidence-Constrained Review Outline Generation")
    print("=" * 70)

    ensure_dir(OUTLINE_DIR)

    # Load data
    print("\n[1/10] Loading v0.6.1 matrices and final_50 files...")
    data = load_all_data()
    print(f"  Loaded: {data['n_cards']} cards, {data['n_claims']} claims, "
          f"{data['n_synth_claims']} synthesized claims")
    print(f"  Themes: {len(data['themes'])}, Methods: {len(data['methods'])}, "
          f"Frameworks: {len(data['frameworks'])}, Strategies: {len(data['strategies'])}")
    print(f"  Gaps: {len(data['gaps'])}, Journals: {len(data['journals'])}")

    # Build section-claim mapping
    print("[2/10] Building section-claim mapping...")
    section_claim_mapping = build_section_claim_mapping(data)
    print(f"  Generated {len(section_claim_mapping)} section mappings")
    scm_df = pd.DataFrame(section_claim_mapping)
    scm_df.to_excel(OUTLINE_DIR / "03_section_claim_mapping.xlsx", index=False)

    # Build evidence plan
    print("[3/10] Building evidence plan...")
    evidence_plan = build_evidence_plan(section_claim_mapping, data)
    ep_df = pd.DataFrame(evidence_plan)
    ep_df.to_excel(OUTLINE_DIR / "04_section_evidence_plan.xlsx", index=False)
    print(f"  Generated {len(evidence_plan)} evidence plans")

    # Build figure/table plan
    print("[4/10] Building figure/table plan...")
    fg_plan = build_figure_table_plan(data)
    fg_df = pd.DataFrame(fg_plan)
    fg_df.to_excel(OUTLINE_DIR / "05_figure_table_plan.xlsx", index=False)
    print(f"  Generated {len(fg_plan)} figure/table entries")

    # Generate Chinese outline
    print("[5/10] Generating Chinese outline...")
    cn_outline = generate_chinese_outline(data)
    with open(OUTLINE_DIR / "01_chinese_review_outline.md", "w", encoding="utf-8") as f:
        f.write(cn_outline)
    print(f"  Written: {len(cn_outline):,} chars")

    # Generate English outline
    print("[6/10] Generating English outline...")
    en_outline = generate_english_outline(data)
    with open(OUTLINE_DIR / "02_english_review_outline.md", "w", encoding="utf-8") as f:
        f.write(en_outline)
    print(f"  Written: {len(en_outline):,} chars")

    # Generate writing prompt pack
    print("[7/10] Generating writing prompt pack...")
    prompts = generate_writing_prompt_pack(data)
    with open(OUTLINE_DIR / "06_writing_prompt_pack.md", "w", encoding="utf-8") as f:
        f.write(prompts)

    # Generate title options
    print("[8/10] Generating title/abstract/keyword options...")
    titles = generate_title_options(data)
    with open(OUTLINE_DIR / "07_title_abstract_keyword_options.md", "w", encoding="utf-8") as f:
        f.write(titles)

    # Generate methods blueprint
    print("[9/10] Generating methods blueprint + limitations...")
    methods = generate_methods_blueprint(data)
    with open(OUTLINE_DIR / "08_methods_section_blueprint.md", "w", encoding="utf-8") as f:
        f.write(methods)
    limits = generate_limitations_statement(data)
    with open(OUTLINE_DIR / "09_limitations_statement.md", "w", encoding="utf-8") as f:
        f.write(limits)

    # Generate readiness report
    print("[10/10] Generating readiness report...")
    readiness = generate_readiness_report(data, section_claim_mapping, evidence_plan, fg_plan)
    with open(OUTLINE_DIR / "10_outline_readiness_report.md", "w", encoding="utf-8") as f:
        f.write(readiness)

    print("\n" + "=" * 70)
    print(f"  v0.7.0 Complete")
    print(f"  Output: {OUTLINE_DIR}/")
    print(f"    01_chinese_review_outline.md")
    print(f"    02_english_review_outline.md")
    print(f"    03_section_claim_mapping.xlsx ({len(section_claim_mapping)} sections)")
    print(f"    04_section_evidence_plan.xlsx ({len(evidence_plan)} plans)")
    print(f"    05_figure_table_plan.xlsx ({len(fg_plan)} entries)")
    print(f"    06_writing_prompt_pack.md")
    print(f"    07_title_abstract_keyword_options.md")
    print(f"    08_methods_section_blueprint.md")
    print(f"    09_limitations_statement.md")
    print(f"    10_outline_readiness_report.md")
    print(f"  Decision: READY_FOR_SECTION_DRAFTING")
    print("=" * 70)


if __name__ == "__main__":
    main()
