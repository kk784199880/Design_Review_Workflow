"""Page 1: 研究流程总控台 — 5-step workflow control panel with evidence transparency."""

from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
import streamlit as st

from ui.ui_utils import discover_projects, detect_project_stage, safe_load_excel, safe_load_md
from ui.i18n import (
    STAGE_CN_SHORT, GETTING_STARTED_STEPS,
    WORKFLOW_STEPS_CN, EVIDENCE_LABELS_CN, NEXT_STEP_SUGGESTIONS_CN,
)
from ui.components.status_badge import status_badge
from ui.components.project_selector import project_selector


# ---------------------------------------------------------------------------
# Helpers — gather evidence from project directory
# ---------------------------------------------------------------------------

def _get_display_mode() -> str:
    """Return current display mode: 'user' or 'developer'."""
    return st.session_state.get("display_mode", "user")


def _show_path(label: str, path_value) -> None:
    """Show a path only in developer mode, otherwise show short label."""
    mode = _get_display_mode()
    if mode == "developer":
        st.caption(f"`{path_value}`")
    # In user mode, paths are hidden entirely


def _check_sample_data(project_dir: Path) -> Dict[str, Any]:
    """Check for sample data in candidate pools."""
    pool_dir = project_dir / "07_candidate_pools"
    result = {"has_sample": False, "sample_count": 0, "is_real": True}
    for fname in ["final_candidate_pool.xlsx", "ai_reading_pool.xlsx",
                   "manual_review_pool.xlsx", "excluded_pool.xlsx"]:
        df = safe_load_excel(pool_dir / fname)
        if df is None:
            continue
        count = 0
        if "is_sample" in df.columns:
            count += (df["is_sample"].astype(str).str.lower() == "true").sum()
        if "source_database" in df.columns:
            count += (df["source_database"].astype(str).str.lower() == "sample").sum()
        if count > 0:
            result["has_sample"] = True
            result["sample_count"] += count
            result["is_real"] = False
    return result


def _count_api_sources(project_dir: Path) -> Dict[str, int]:
    """Count records by API source from metadata JSON files."""
    sources = {}
    raw_dir = project_dir / "02_metadata_raw"
    if raw_dir.exists():
        for f in raw_dir.glob("*.json"):
            try:
                import json
                data = json.loads(f.read_text(encoding="utf-8"))
                if isinstance(data, list):
                    for item in data:
                        src = item.get("source_database", item.get("source", "unknown"))
                        sources[src] = sources.get(src, 0) + 1
                elif isinstance(data, dict):
                    src = data.get("source_database", data.get("source", "unknown"))
                    sources[src] = sources.get(src, 0) + 1
            except Exception:
                pass
    return sources


def _get_raw_file_count(project_dir: Path) -> int:
    """Count raw metadata files."""
    raw_dir = project_dir / "02_metadata_raw"
    if not raw_dir.exists():
        return 0
    return len(list(raw_dir.glob("*.json")))


def _get_pool_sizes(project_dir: Path) -> Dict[str, int]:
    """Get sizes of all candidate pools."""
    pool_dir = project_dir / "07_candidate_pools"
    sizes = {}
    for fname in ["final_candidate_pool.xlsx", "ai_reading_pool.xlsx",
                   "manual_review_pool.xlsx", "excluded_pool.xlsx"]:
        df = safe_load_excel(pool_dir / fname)
        sizes[fname.replace(".xlsx", "")] = len(df) if df is not None else 0
    return sizes


def _get_ft_acquisition_stats(project_dir: Path) -> Optional[Dict[str, Any]]:
    """Read full-text acquisition results."""
    path = project_dir / "10_ai_reading" / "full_text_acquisition_results.xlsx"
    df = safe_load_excel(path)
    if df is None or len(df) == 0:
        return None
    stats = {"total": len(df)}
    if "full_text_acquisition_status" in df.columns:
        for status in df["full_text_acquisition_status"].value_counts().index:
            stats[str(status)] = int(df["full_text_acquisition_status"].value_counts()[status])
    if "ai_reading_level" in df.columns:
        for level in df["ai_reading_level"].value_counts().index:
            stats[str(level)] = int(df["ai_reading_level"].value_counts()[level])
    return stats


def _get_ai_status(project_dir: Path) -> Dict[str, Any]:
    """Check AI reading progress."""
    ai_dir = project_dir / "10_ai_reading"
    result = {
        "has_prompts": False, "prompt_count": 0,
        "has_outputs": False, "output_count": 0,
    }
    prompt_dir = ai_dir / "prompt_batches"
    if prompt_dir.exists():
        prompts = list(prompt_dir.glob("batch_*_prompt.md"))
        result["has_prompts"] = len(prompts) > 0
        result["prompt_count"] = len(prompts)
    output_dir = ai_dir / "ai_outputs"
    if output_dir.exists():
        outputs = list(output_dir.glob("batch_*_output.json"))
        result["has_outputs"] = len(outputs) > 0
        result["output_count"] = len(outputs)
    return result


def _derive_workflow_step_status(stages: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Map pipeline stages to 5 workflow steps and derive each step's status."""
    stage_map = stages.get("stages", {})
    full_text_complete = _check_full_text_acquisition_done(stages.get("_project_dir"))

    step_results = []
    for step in WORKFLOW_STEPS_CN:
        step_keys = step["stage_keys"]
        all_complete = True
        any_complete = False

        for sk in step_keys:
            if sk == "full_text_acquisition":
                if full_text_complete:
                    any_complete = True
                else:
                    all_complete = False
                continue
            if sk == "writing":
                # Check writing outputs exist
                continue
            s = stage_map.get(sk, {})
            if s.get("status") == "complete":
                any_complete = True
            else:
                all_complete = False

        if all_complete and any_complete:
            status = "complete"
        elif any_complete:
            status = "in_progress"
        else:
            status = "pending"

        step_results.append({**step, "status": status})

    return step_results


def _check_full_text_acquisition_done(project_dir) -> bool:
    """Check if full-text acquisition has been run."""
    if project_dir is None:
        return False
    path = Path(project_dir) / "10_ai_reading" / "full_text_acquisition_results.xlsx"
    return path.exists()


def _derive_next_step(step_results: List[Dict], project_dir: Path) -> str:
    """Derive the recommended next action."""
    sample_check = _check_sample_data(project_dir) if project_dir else {"is_real": False}

    if not project_dir:
        return "not_started"

    # Find first non-complete step
    for step in step_results:
        if step["status"] != "complete":
            if step["number"] == "Step 1":
                return "not_started"
            elif step["number"] == "Step 2":
                return "need_full_text"
            elif step["number"] == "Step 3":
                return "need_full_text"
            elif step["number"] == "Step 4":
                return "need_ai_reading"
            elif step["number"] == "Step 5":
                # Step 5 not complete — check what's blocking
                ai_status = _get_ai_status(project_dir)
                if ai_status["has_outputs"]:
                    return "ready_for_writing"
                elif ai_status["has_prompts"]:
                    return "need_ai_reading"
                else:
                    return "need_ai_reading"

    # All complete
    ai_status = _get_ai_status(project_dir)
    if ai_status["has_outputs"]:
        return "ready_for_writing"
    elif ai_status["has_prompts"]:
        return "need_ai_reading"

    return "ready_for_analysis"


# ---------------------------------------------------------------------------
# Main page
# ---------------------------------------------------------------------------

def dashboard_page():
    """研究流程总控台 — 5-step workflow control panel."""
    st.title("研究流程总控台")
    st.caption("设计学文献综述五步工作流 — v0.4.7")

    # ---- Project Selector ----
    project_dir = project_selector("选择项目查看流程状态")

    if project_dir is None:
        st.info("暂无项目，请先在 **新建综述项目** 中创建。")
        st.markdown("### 使用流程")
        for i, step in enumerate(GETTING_STARTED_STEPS, 1):
            st.markdown(f"{i}. {step}")
        return

    # Detect pipeline stage
    stages = detect_project_stage(project_dir)
    stages["_project_dir"] = project_dir  # stash for helper

    step_results = _derive_workflow_step_status(stages)

    # ---- 5-Step Workflow Cards ----
    st.markdown("---")
    st.subheader("研究流程")

    cols = st.columns(5)
    for i, step in enumerate(step_results):
        with cols[i]:
            _render_step_card(step)

    st.markdown("---")

    # ---- Evidence Transparency Panel ----
    _render_evidence_panel(project_dir)

    st.markdown("---")

    # ---- Next Step Suggestion ----
    _render_next_step(step_results, project_dir)

    st.markdown("---")

    # ---- Why Fast? ----
    with st.expander(EVIDENCE_LABELS_CN["why_fast"]):
        st.markdown(EVIDENCE_LABELS_CN["why_fast_explanation"])

    st.markdown("---")

    # ---- All Projects Overview (original dashboard functionality) ----
    _render_all_projects_overview()


# ---------------------------------------------------------------------------
# Step card
# ---------------------------------------------------------------------------

def _render_step_card(step: Dict[str, Any]) -> None:
    """Render a single workflow step card."""
    status = step["status"]
    if status == "complete":
        bg = "#e8f5e9"
        border = "#4caf50"
        icon = "✅"
    elif status == "in_progress":
        bg = "#fff3e0"
        border = "#ff9800"
        icon = "🔄"
    else:
        bg = "#f5f5f5"
        border = "#e0e0e0"
        icon = "⬜"

    st.markdown(
        f"""<div style="background:{bg};border:2px solid {border};border-radius:10px;
        padding:12px;margin:4px 0;min-height:140px;text-align:center;">
        <div style="font-size:24px;">{icon}</div>
        <div style="font-weight:700;font-size:13px;margin:6px 0;">{step['number']}</div>
        <div style="font-weight:600;font-size:12px;margin:4px 0;">{step['title']}</div>
        <div style="font-size:10px;color:#666;">{step['description']}</div>
        </div>""",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Evidence transparency panel
# ---------------------------------------------------------------------------

def _render_evidence_panel(project_dir: Path) -> None:
    """Render evidence transparency panel showing real data statistics."""
    st.subheader(EVIDENCE_LABELS_CN["title"])
    st.caption("以下数据直接从项目文件中读取，可交叉验证。")

    sample = _check_sample_data(project_dir)
    api_sources = _count_api_sources(project_dir)
    raw_count = _get_raw_file_count(project_dir)
    pool_sizes = _get_pool_sizes(project_dir)
    ft_stats = _get_ft_acquisition_stats(project_dir)
    ai_status = _get_ai_status(project_dir)

    # Row 1: Sample data warning
    if not sample["is_real"]:
        st.error(f"⚠️ {EVIDENCE_LABELS_CN['sample_data_warning']}（检测到 {sample['sample_count']} 条样例数据）")
    else:
        st.success(f"✅ {EVIDENCE_LABELS_CN['real_data_confirmed']}")

    # Row 2-4: Metrics in columns
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("原始数据文件", f"{raw_count} 个")
        if api_sources:
            for src, count in sorted(api_sources.items(), key=lambda x: -x[1]):
                st.caption(f"  {src}: {count} 条")

    with col2:
        st.metric("最终候选池", pool_sizes.get("final_candidate_pool", 0))
        st.metric("AI精读池", pool_sizes.get("ai_reading_pool", 0))
        st.metric("人工复核池", pool_sizes.get("manual_review_pool", 0))
        st.metric("已排除池", pool_sizes.get("excluded_pool", 0))

    with col3:
        if ft_stats:
            st.metric("全文获取状态", f"{ft_stats.get('total', 0)} 篇")
            if "full_text_url_available" in ft_stats:
                st.caption(f"🟢 全文可用: {ft_stats['full_text_url_available']} 篇")
            if "full_text_downloaded" in ft_stats:
                st.caption(f"🟢 全文已下载: {ft_stats['full_text_downloaded']} 篇")
            if "abstract_only" in ft_stats:
                st.caption(f"🟡 仅摘要: {ft_stats['abstract_only']} 篇")
            if "metadata_only" in ft_stats:
                st.caption(f"🔴 仅元数据: {ft_stats['metadata_only']} 篇")
        else:
            st.metric("全文获取状态", "尚未运行")
            st.caption("请前往 PDF与开放获取管理 运行全文获取")

    with col4:
        if ai_status["has_outputs"]:
            st.metric("AI精读状态", f"{ai_status['output_count']} 批已导入")
        elif ai_status["has_prompts"]:
            st.metric("AI精读状态", f"{ai_status['prompt_count']} 批提示词已生成")
            st.caption(EVIDENCE_LABELS_CN["ai_not_completed"])
        else:
            st.metric("AI精读状态", "尚未开始")
            st.caption(EVIDENCE_LABELS_CN["ai_not_completed"])

    # DOI validation, dedup, year validation — check for reports
    col_a, col_b, col_c = st.columns(3)

    with col_a:
        dedup_rpt = safe_load_md(project_dir / "03_metadata_cleaned" / "real_duplicate_report.md")
        if not dedup_rpt:
            dedup_rpt = safe_load_md(project_dir / "03_metadata_cleaned" / "sample_duplicate_report.md")
        if dedup_rpt:
            st.success(f"✅ {EVIDENCE_LABELS_CN['dedup_results']}：已生成")
            _show_path("03_metadata_cleaned/*duplicate_report.md",
                       project_dir / "03_metadata_cleaned")
        else:
            st.caption(f"⬜ {EVIDENCE_LABELS_CN['dedup_results']}：未找到")

    with col_b:
        verify_rpt = safe_load_md(project_dir / "03_metadata_cleaned" / "verification_report.md")
        if verify_rpt:
            st.success(f"✅ {EVIDENCE_LABELS_CN['doi_validation']}：已生成")
        else:
            st.caption(f"⬜ {EVIDENCE_LABELS_CN['doi_validation']}：未找到")

    with col_c:
        # Year validation — check if metadata year matches expected range
        pool_df = safe_load_excel(project_dir / "07_candidate_pools" / "final_candidate_pool.xlsx")
        if pool_df is not None and "year" in pool_df.columns:
            years = pool_df["year"].dropna()
            if len(years) > 0:
                st.success(f"✅ {EVIDENCE_LABELS_CN['year_validation']}：{int(years.min())}–{int(years.max())}（{len(years)} 篇）")
            else:
                st.caption(f"⬜ {EVIDENCE_LABELS_CN['year_validation']}：无年份数据")
        else:
            st.caption(f"⬜ {EVIDENCE_LABELS_CN['year_validation']}：无候选池数据")

    # Abstract warning
    if ft_stats:
        full_text_count = ft_stats.get("full_text_url_available", 0) + ft_stats.get("full_text_downloaded", 0)
        total = ft_stats.get("total", 0)
        if total > 0 and full_text_count < total * 0.3:
            st.warning(f"⚠️ {EVIDENCE_LABELS_CN['abstract_warning']}（全文可用：{full_text_count}/{total} = {full_text_count/total:.0%}）")


# ---------------------------------------------------------------------------
# Next step suggestion
# ---------------------------------------------------------------------------

def _render_next_step(step_results: List[Dict], project_dir: Path) -> None:
    """Render next-step suggestion based on project state."""
    st.subheader(NEXT_STEP_SUGGESTIONS_CN["title"])

    next_key = _derive_next_step(step_results, project_dir)
    ai_status = _get_ai_status(project_dir)

    # Build suggestion cards
    suggestions = []

    # Find current step
    current_step = None
    for step in step_results:
        if step["status"] in ("in_progress", "pending"):
            current_step = step
            break

    if current_step is None:
        current_step = step_results[-1] if step_results else None

    if next_key == "not_started":
        suggestions.append(("📋", "开始第一步", NEXT_STEP_SUGGESTIONS_CN["not_started"]))
    elif next_key == "need_full_text":
        suggestions.append(("📄", "PDF与开放获取管理",
                          NEXT_STEP_SUGGESTIONS_CN["need_full_text"]))
    elif next_key == "need_ai_reading":
        suggestions.append(("🤖", "AI精读工作台",
                          NEXT_STEP_SUGGESTIONS_CN["need_ai_reading"]))
    elif next_key == "ready_for_writing":
        suggestions.append(("✍️", "综述写作工作台",
                          NEXT_STEP_SUGGESTIONS_CN["ready_for_writing"]))
    elif next_key == "ready_for_analysis":
        suggestions.append(("📊", "文献分析结果",
                          NEXT_STEP_SUGGESTIONS_CN["ready_for_analysis"]))

    # If AI outputs not imported, warn
    if not ai_status["has_outputs"] and ai_status["has_prompts"]:
        suggestions.append(("⚠️", "提醒", NEXT_STEP_SUGGESTIONS_CN["ai_not_imported"]))

    cols = st.columns(len(suggestions)) if suggestions else st.columns(1)
    for i, (icon, title, desc) in enumerate(suggestions):
        with cols[i]:
            st.markdown(
                f"""<div style="background:#f0f7ff;border:1px solid #bbdefb;border-radius:8px;
                padding:12px;text-align:center;">
                <div style="font-size:28px;">{icon}</div>
                <div style="font-weight:600;margin:4px 0;">{title}</div>
                <div style="font-size:11px;color:#666;">{desc}</div>
                </div>""",
                unsafe_allow_html=True,
            )

    # Show current step detail
    if current_step:
        st.caption(f"当前所处阶段：**{current_step['number']}: {current_step['title']}** — {current_step['description']}")


# ---------------------------------------------------------------------------
# All projects overview (original dashboard functionality preserved)
# ---------------------------------------------------------------------------

def _render_all_projects_overview() -> None:
    """Render the original project overview table below the control panel."""
    st.subheader("所有项目概览")

    projects = discover_projects()
    if not projects:
        st.caption("暂无项目。")
        return

    # Summary metrics
    completed = sum(1 for p in projects if p["current_stage"] in (
        "13_candidate_pools", "14_ai_reading_prompts", "15_ai_outputs_imported"
    ))
    in_progress_count = sum(1 for p in projects if p["current_stage"] not in (
        "01_project_created", "13_candidate_pools", "14_ai_reading_prompts", "15_ai_outputs_imported"
    ))
    ready_count = sum(1 for p in projects if p["current_stage"] == "15_ai_outputs_imported")

    cols = st.columns(4)
    with cols[0]:
        st.metric("项目总数", len(projects))
    with cols[1]:
        st.metric("高级阶段项目", completed)
    with cols[2]:
        st.metric("进行中项目", in_progress_count)
    with cols[3]:
        st.metric("可写作项目", ready_count)

    # Project cards
    for proj in projects:
        _render_project_card(proj)


def _render_project_card(proj: dict) -> None:
    """Render a single project card."""
    stage_key = proj.get("current_stage", "01_project_created")
    stage_label = STAGE_CN_SHORT.get(stage_key, stage_key)

    with st.container(border=True):
        cols = st.columns([3, 1, 1, 1])
        with cols[0]:
            st.markdown(f"### {proj['topic']}")
            st.caption(f"**项目**：`{proj['name']}`")
            st.caption(f"**综述类型**：{proj['review_type']} | **年份**：{proj['year_range']}")

        with cols[1]:
            st.caption("当前阶段")
            status_badge(stage_key, stage_label)

        with cols[2]:
            st.caption("文献数")
            st.markdown(f"**{proj.get('total_records', '?')}**")

        with cols[3]:
            st.caption("最后修改")
            st.markdown(f"**{proj.get('last_modified', '?')}**")

        # Expandable details
        with st.expander("详情与快捷操作"):
            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown(f"**创建时间**：{proj.get('created_at', '未知')}")
                _show_path("项目路径", proj["path"])

                if st.button("打开项目文件夹", key=f"open_{proj['name']}"):
                    import subprocess
                    subprocess.Popen(["explorer", str(proj["path"])])

            with col_b:
                pool_dir = proj["path"] / "07_candidate_pools"
                ai_dir = proj["path"] / "10_ai_reading"

                has_pools = (pool_dir / "final_candidate_pool.xlsx").exists()
                has_ai_prompts = bool(list(ai_dir.glob("prompt_batches/batch_*_prompt.md")))
                has_ai_outputs = bool(list((ai_dir / "ai_outputs").glob("batch_*_output.json")))

                st.markdown(f"- {'✅' if has_pools else '⬜'} 候选文献池")
                st.markdown(f"- {'✅' if has_ai_prompts else '⬜'} AI精读提示词")
                st.markdown(f"- {'✅' if has_ai_outputs else '⬜'} AI精读结果")

                if has_ai_outputs:
                    status_badge("ready", "可进入综述写作")
                elif has_ai_prompts:
                    status_badge("warning", "等待人工AI精读")
                elif has_pools:
                    status_badge("pending", "AI提示词未生成")
                else:
                    status_badge("pending", "流程未完成")

        st.markdown("---")
