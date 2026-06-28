"""Pipeline stage progress tracker with expandable per-stage details."""

from pathlib import Path
from typing import Dict

import streamlit as st

from ui.i18n import STAGE_CN, STAGE_OUTPUT_CN
from .status_badge import status_badge

STAGE_LABELS = [
    ("01_project_created",      "01 项目已创建",           "00_project_config/topic.yaml"),
    ("02_search_queries",       "02 检索策略已生成",       "01_search_logs/"),
    ("03_metadata_fetch",       "03 文献元数据已获取",     "02_metadata_raw/"),
    ("04_deduplication",        "04 去重已完成",           "03_metadata_cleaned/real_duplicate_report.md"),
    ("05_oa_check",             "05 开放获取状态已检查",   "04_pdfs/oa_status_report.md"),
    ("06_verification",         "06 文献真实性校验已完成", "03_metadata_cleaned/verification_report.md"),
    ("07_relevance_scoring",    "07 相关性评分已完成",     "03_metadata_cleaned/relevance_report.md"),
    ("08_classification",       "08 主题/方法/理论分类已完成", "06_analysis/real_classification_matrix.xlsx"),
    ("09_prisma",               "09 PRISMA流程已生成",     "06_analysis/real_prisma_flow.svg"),
    ("10_visualization",        "10 可视化图表已生成",     "06_analysis/figures/"),
    ("11_outputs",              "11 文献统计分析已生成",   "06_analysis/real_literature_matrix.xlsx"),
    ("12_quality_audit",        "12 数据质量审计已完成",   "06_analysis/data_quality_audit_report.md"),
    ("13_candidate_pools",      "13 候选文献池已生成",     "07_candidate_pools/"),
    ("14_ai_reading_prompts",   "14 批量AI精读提示词已生成", "10_ai_reading/prompt_batches/"),
    ("15_ai_outputs_imported",  "15 AI精读结果已导入",     "10_ai_reading/ai_outputs/"),
]


def render_pipeline_progress(stages: Dict[str, Dict], project_dir: Path = None) -> None:
    """Render a vertical pipeline progress tracker.

    Args:
        stages: Dict mapping stage_key -> {status, timestamp, ...}
        project_dir: Optional project directory for file links
    """
    completed = sum(
        1 for s in stages.values()
        if isinstance(s, dict) and s.get("status") in ("complete", "completed")
    )
    total = len(STAGE_LABELS)
    progress = completed / total if total > 0 else 0

    st.progress(progress, text=f"流程进度：{completed}/{total} 个阶段已完成")

    st.markdown("---")

    for stage_key, stage_label, output_path in STAGE_LABELS:
        stage_data = stages.get(stage_key, {"status": "pending"})
        if isinstance(stage_data, str):
            status = stage_data
        else:
            status = stage_data.get("status", "pending")

        cols = st.columns([1, 4, 2])
        with cols[0]:
            status_badge(status)
        with cols[1]:
            st.markdown(f"**{stage_label}**")
        with cols[2]:
            st.caption(output_path)
