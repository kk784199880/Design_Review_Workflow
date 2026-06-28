"""Page 3: 文献检索进度 — per-stage progress for a single project."""

from pathlib import Path

import streamlit as st

from ui.ui_utils import find_file, safe_load_md, safe_load_excel, detect_project_stage
from ui.project_status import ProjectStatus
from ui.components.project_selector import project_selector
from ui.components.progress_tracker import render_pipeline_progress
from ui.components.file_viewer import render_file_viewer


def search_pipeline_page():
    """Display pipeline stage progress and reports for a project."""
    st.title("文献检索进度")
    st.caption("跟踪流程进度、查看报告、重新运行阶段。")

    project_dir = project_selector()
    if project_dir is None:
        return

    ps = ProjectStatus(project_dir)
    status = ps.load()
    stages = status.get("stages", {})

    st.subheader(f"流程：{project_dir.name}")

    # --- Progress tracker ---
    render_pipeline_progress(stages, project_dir)

    # --- Action buttons ---
    st.markdown("---")
    st.subheader("操作")

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        if st.button("打开项目文件夹", use_container_width=True):
            import subprocess
            subprocess.Popen(["explorer", str(project_dir)])
    with col2:
        st.button("重新检索", use_container_width=True, disabled=True, help="请在新建综述项目页面操作")
    with col3:
        st.button("重新质量筛选", use_container_width=True, disabled=True, help="命令行：scripts/run_quality_pipeline.py")
    with col4:
        st.button("重新数据审计", use_container_width=True, disabled=True, help="命令行：scripts/run_data_audit.py")
    with col5:
        st.button("生成AI提示词", use_container_width=True, disabled=True, help="请在AI精读工作台操作")

    # --- Reports ---
    st.markdown("---")
    st.subheader("报告与日志")

    _render_report_section(project_dir)


def _render_report_section(project_dir: Path) -> None:
    """Show expandable report sections."""
    reports = [
        ("检索日志", find_file(project_dir, "01_search_logs/real_search_log.xlsx", "01_search_logs/search_log.xlsx")),
        ("去重报告", find_file(project_dir, "03_metadata_cleaned/real_duplicate_report.md", "03_metadata_cleaned/sample_duplicate_report.md")),
        ("跨库重叠报告", find_file(project_dir, "03_metadata_cleaned/real_cross_source_overlap.md")),
        ("文献校验报告", find_file(project_dir, "03_metadata_cleaned/verification_report.md")),
        ("相关性评分报告", find_file(project_dir, "03_metadata_cleaned/relevance_report.md")),
        ("分类报告", find_file(project_dir, "06_analysis/classification_report.md")),
        ("数据质量审计报告", find_file(project_dir, "06_analysis/data_quality_audit_report.md")),
        ("PRISMA流程报告", find_file(project_dir, "06_analysis/real_prisma_flow.md", "06_analysis/prisma_flow.md")),
        ("候选文献池清单", find_file(project_dir, "07_candidate_pools/v0.4_ai_reading_input_manifest.md")),
    ]

    for title, filepath in reports:
        with st.expander(f"{title} {'✅' if filepath else '⬜'}"):
            if filepath:
                render_file_viewer(filepath)
            else:
                st.info("尚未生成。")

    # Next-step suggestion
    from ui.i18n import NEXT_STEP_SUGGESTIONS_CN
    st.markdown("---")
    st.subheader(NEXT_STEP_SUGGESTIONS_CN["title"])
    _render_page_next_step(project_dir)


def _render_page_next_step(project_dir: Path) -> None:
    """Render next-step suggestion for search pipeline page."""
    from ui.i18n import NEXT_STEP_SUGGESTIONS_CN

    pool_dir = project_dir / "07_candidate_pools"
    has_pools = (pool_dir / "final_candidate_pool.xlsx").exists()
    ai_dir = project_dir / "10_ai_reading"
    has_ft_results = (ai_dir / "full_text_acquisition_results.xlsx").exists()
    has_prompts = bool(list(ai_dir.glob("prompt_batches/batch_*_prompt.md")) if ai_dir.exists() else [])
    has_outputs = bool(list((ai_dir / "ai_outputs").glob("batch_*_output.json")) if (ai_dir / "ai_outputs").exists() else [])

    if has_outputs:
        st.success(f"✅ {NEXT_STEP_SUGGESTIONS_CN['ready_for_writing']}")
    elif has_prompts:
        st.info(f"📋 {NEXT_STEP_SUGGESTIONS_CN['need_ai_reading']}")
    elif has_ft_results:
        st.info(f"📄 {NEXT_STEP_SUGGESTIONS_CN['need_ai_reading']}")
    elif has_pools:
        st.info(f"📄 {NEXT_STEP_SUGGESTIONS_CN['need_full_text']}")
    else:
        st.info(f"🔍 {NEXT_STEP_SUGGESTIONS_CN['not_started']}")
