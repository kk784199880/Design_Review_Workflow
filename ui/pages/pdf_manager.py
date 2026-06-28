"""Page 5: PDF与开放获取管理 — manage open access PDFs and full-text acquisition."""

from pathlib import Path

import pandas as pd
import streamlit as st

from ui.ui_utils import find_file, safe_load_excel, safe_load_md, discover_projects
from ui.components.project_selector import project_selector, get_selected_project_path
from ui.components.metric_cards import render_metric_row
from ui.i18n import (
    FULL_TEXT_ACQUISITION_CN,
    ACQUISITION_STATUS_CN,
    ACQUISITION_SOURCE_CN,
    AUDIT_CN,
    BUTTON_CN,
    MESSAGES_CN,
)


def pdf_manager_page():
    """Display OA PDF status, full-text acquisition, and audit management."""
    st.title("PDF与开放获取管理")
    st.caption("管理开放获取PDF、全自动合法全文获取与抽样审计 — v0.4.5")

    project_dir = project_selector()
    if project_dir is None:
        return

    # --- OA statistics ---
    st.subheader("开放获取状态")

    matrix_path = find_file(
        project_dir,
        "03_metadata_cleaned/real_quality_literature_matrix.xlsx",
        "03_metadata_cleaned/quality_literature_matrix.xlsx",
    )

    oa_stats = _compute_oa_stats(project_dir, matrix_path)
    if oa_stats:
        render_metric_row([
            {"label": "OA可用", "value": oa_stats.get("oa_count", 0)},
            {"label": "OA PDF链接", "value": oa_stats.get("pdf_url_count", 0)},
            {"label": "已下载PDF", "value": oa_stats.get("downloaded", 0)},
            {"label": "手动上传", "value": oa_stats.get("manual", 0)},
        ])

    # --- Full-text acquisition status (v0.4.5) ---
    acquisition_report_path = find_file(
        project_dir, "10_ai_reading/full_text_acquisition_report.xlsx"
    )
    if acquisition_report_path and acquisition_report_path.exists():
        df = safe_load_excel(acquisition_report_path)
        if df is not None and len(df) > 0:
            st.markdown("---")
            st.subheader("全文获取摘要")
            # Build a simple metrics view from report
            report_data = {}
            for _, row in df.iterrows():
                key = str(row.iloc[0])
                val = row.iloc[1]
                report_data[key] = val

            cols = st.columns(4)
            with cols[0]:
                st.metric("文献总数", report_data.get("文献总数", "?"))
            with cols[1]:
                st.metric("全文链接可用", report_data.get("全文链接可用", "?"))
            with cols[2]:
                st.metric("仅摘要可用", report_data.get("仅摘要可用", "?"))
            with cols[3]:
                st.metric("仅元数据可用", report_data.get("仅元数据可用", "?"))

    # --- OA report ---
    oa_report_path = find_file(project_dir, "04_pdfs/oa_status_report.md")
    if oa_report_path:
        with st.expander("OA状态报告"):
            content = safe_load_md(oa_report_path)
            if content:
                st.markdown(content)

    # --- v0.4.5 Acquisition Actions ---
    st.markdown("---")
    st.subheader("全自动合法全文获取")

    st.caption(
        "查询链：Unpaywall → CORE → OpenAlex → Semantic Scholar → Crossref → 出版社页面。"
        "仅使用合法开放获取来源，不绕过付费墙。"
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button(FULL_TEXT_ACQUISITION_CN["run_acquisition"], use_container_width=True):
            _run_full_text_acquisition(project_dir)
    with col2:
        if st.button(FULL_TEXT_ACQUISITION_CN["download_oa_pdfs"], use_container_width=True):
            _download_oa_pdfs(project_dir)
    with col3:
        if st.button(FULL_TEXT_ACQUISITION_CN["acquisition_report"], use_container_width=True):
            _show_acquisition_report(project_dir)

    # --- v0.4.5 Audit Actions ---
    st.markdown("---")
    st.subheader("分层抽样审计")

    st.caption(
        "分层抽样策略：1)核心证据全部 2)高被引前25% 3)仅摘要高风险 4)低置信度 5)随机10%。"
        "人工只需抽检，不需批量补全文。"
    )

    col_a1, col_a2, col_a3 = st.columns(3)
    with col_a1:
        if st.button(AUDIT_CN["run_audit"], use_container_width=True):
            _run_audit_sampling(project_dir)
    with col_a2:
        if st.button(AUDIT_CN["view_audit_results"], use_container_width=True):
            _show_audit_results(project_dir)

    # --- Classic OA actions ---
    st.markdown("---")
    st.subheader("经典操作")

    col_b1, col_b2, col_b3 = st.columns(3)
    with col_b1:
        if st.button(BUTTON_CN.get("Check OA via Unpaywall", "通过Unpaywall检查OA状态"), use_container_width=True):
            _run_oa_check(project_dir)
    with col_b2:
        if st.button("打开PDF文件夹", use_container_width=True):
            import subprocess
            pdf_dir = project_dir / "04_pdfs"
            subprocess.Popen(["explorer", str(pdf_dir)])

    # --- Manual upload ---
    st.markdown("---")
    st.subheader("手动上传PDF")
    st.caption("登记手动获取的PDF文件，仅记录文件路径。")

    uploaded = st.file_uploader("上传PDF", type=["pdf"], key="pdf_upload")
    if uploaded:
        manual_dir = project_dir / "04_pdfs" / "manual_upload"
        manual_dir.mkdir(parents=True, exist_ok=True)
        dest = manual_dir / uploaded.name
        dest.write_bytes(uploaded.getvalue())
        st.success(f"已保存至：{dest}")

    # --- OA status table ---
    st.markdown("---")
    st.subheader("逐条OA状态")

    if matrix_path and matrix_path.exists():
        df = safe_load_excel(matrix_path)
        if df is not None:
            oa_cols = [c for c in ["title", "doi", "open_access_status", "pdf_url", "journal", "year"] if c in df.columns]
            if oa_cols:
                st.dataframe(df[oa_cols], use_container_width=True, height=400)

    # --- Full text results table (v0.4.5) ---
    results_path = project_dir / "10_ai_reading" / "full_text_acquisition_results.xlsx"
    if results_path.exists():
        st.markdown("---")
        st.subheader("全文获取详细结果")
        df = safe_load_excel(results_path)
        if df is not None:
            st.dataframe(df, use_container_width=True, height=400)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _compute_oa_stats(project_dir: Path, matrix_path) -> dict:
    """Compute OA statistics from the project."""
    result = {"oa_count": 0, "pdf_url_count": 0, "downloaded": 0, "manual": 0}

    if matrix_path and matrix_path.exists():
        df = safe_load_excel(matrix_path)
        if df is not None:
            if "open_access_status" in df.columns:
                result["oa_count"] = (df["open_access_status"].astype(str).str.lower() == "open").sum()
            if "pdf_url" in df.columns:
                result["pdf_url_count"] = df["pdf_url"].notna().sum()

    oa_dir = project_dir / "04_pdfs" / "open_access"
    if oa_dir.exists():
        result["downloaded"] = len(list(oa_dir.glob("*.pdf")))

    manual_dir = project_dir / "04_pdfs" / "manual_upload"
    if manual_dir.exists():
        result["manual"] = len(list(manual_dir.glob("*.pdf")))

    return result


def _run_oa_check(project_dir: Path) -> None:
    """Run Unpaywall OA check."""
    with st.status("正在通过 Unpaywall 检查OA状态...", expanded=True) as status:
        try:
            from src.pdf_finder import PDFFinder
            matrix_path = find_file(
                project_dir,
                "03_metadata_cleaned/real_quality_literature_matrix.xlsx",
                "03_metadata_cleaned/quality_literature_matrix.xlsx",
            )
            if matrix_path is None:
                status.update(label="未找到文献矩阵", state="error")
                return

            finder = PDFFinder()
            df = pd.read_excel(matrix_path)
            records = df.to_dict("records")
            finder.check_oa_status(records)
            finder.save_oa_report(records, project_dir)
            status.update(label="OA状态检查完成！", state="complete")
        except Exception as e:
            status.update(label=f"OA检查失败：{e}", state="error")


def _run_full_text_acquisition(project_dir: Path) -> None:
    """Run the full-text acquisition cascade (v0.4.5)."""
    pool_path = project_dir / "07_candidate_pools" / "ai_reading_pool.xlsx"
    if not pool_path.exists():
        st.error("未找到AI精读文献池，请先完成候选文献池构建。")
        return

    with st.status("正在执行全自动合法全文获取...", expanded=True) as status:
        try:
            from src.full_text_acquisition_manager import FullTextAcquisitionManager
            from src.config_loader import get_config

            # Get Unpaywall email if configured
            unpaywall_email = None
            try:
                config = get_config()
                unpaywall_email = config.get("unpaywall_email", "")
            except Exception:
                pass

            df = pd.read_excel(pool_path)
            records = df.to_dict("records")
            status.write(f"已加载 {len(records)} 条记录")

            manager = FullTextAcquisitionManager(project_dir, unpaywall_email)
            records = manager.run_full_acquisition(records, download_oa=False)

            report_path = manager.save_acquisition_report()
            results_path = manager.save_acquisition_results(records)

            status.write(f"全文可用: {manager.stats['full_text_url_available']}")
            status.write(f"仅摘要: {manager.stats['abstract_only']}")
            status.write(f"仅元数据: {manager.stats['metadata_only']}")
            status.write(f"报告已保存至: {report_path}")
            status.update(label="全自动合法全文获取完成！", state="complete")
            st.rerun()
        except Exception as e:
            status.update(label=f"全文获取失败：{e}", state="error")


def _download_oa_pdfs(project_dir: Path) -> None:
    """Download OA PDFs for records with legal full-text URLs."""
    results_path = project_dir / "10_ai_reading" / "full_text_acquisition_results.xlsx"
    if not results_path.exists():
        st.warning("请先运行"全自动合法全文获取"以获取全文链接。")
        return

    with st.status("正在下载OA全文...", expanded=True) as status:
        try:
            from src.full_text_acquisition_manager import FullTextAcquisitionManager

            df = pd.read_excel(results_path)
            records = df.to_dict("records")
            manager = FullTextAcquisitionManager(project_dir)
            count = manager._batch_download_oa_pdfs(records)
            status.update(label=f"已下载 {count} 个OA PDF", state="complete")
        except Exception as e:
            status.update(label=f"下载失败：{e}", state="error")


def _show_acquisition_report(project_dir: Path) -> None:
    """Show the full-text acquisition report."""
    report_path = find_file(project_dir, "10_ai_reading/full_text_acquisition_report.xlsx")
    if report_path and report_path.exists():
        df = safe_load_excel(report_path)
        if df is not None:
            st.dataframe(df, use_container_width=True)
    else:
        st.info("获取报告尚未生成，请先运行"全自动合法全文获取"。")


def _run_audit_sampling(project_dir: Path) -> None:
    """Run stratified audit sampling (v0.4.5)."""
    pool_path = project_dir / "07_candidate_pools" / "ai_reading_pool.xlsx"
    if not pool_path.exists():
        st.error("未找到AI精读文献池。")
        return

    with st.status("正在执行分层抽样审计...", expanded=True) as status:
        try:
            from src.audit_sampler import AuditSampler

            df = pd.read_excel(pool_path)
            records = df.to_dict("records")
            status.write(f"已加载 {len(records)} 条记录")

            sampler = AuditSampler(project_dir)
            sample = sampler.run_stratified_sample(records)
            brief_path = sampler.save_audit_brief()

            status.write(f"抽样总数: {len(sample)}/{len(records)}")
            for name, stratum in sampler.strata.items():
                status.write(f"  {name}: {len(stratum)}")
            status.write(f"审计简报已保存至: {brief_path}")
            status.update(label="分层抽样审计完成！", state="complete")
            st.rerun()
        except Exception as e:
            status.update(label=f"审计失败：{e}", state="error")


def _show_audit_results(project_dir: Path) -> None:
    """Show audit results or brief."""
    brief_path = find_file(project_dir, "10_ai_reading/audit_brief.md")
    results_path = project_dir / "10_ai_reading" / "audit_results.xlsx"

    if brief_path and brief_path.exists():
        content = safe_load_md(brief_path)
        if content:
            with st.expander("审计简报"):
                st.markdown(content)

    if results_path.exists():
        df = safe_load_excel(results_path)
        if df is not None:
            st.subheader("审计结果")
            st.dataframe(df, use_container_width=True)
    elif not (brief_path and brief_path.exists()):
        st.info("审计结果尚未生成，请先运行"抽样审计"。")

    # Next-step suggestion
    from ui.i18n import NEXT_STEP_SUGGESTIONS_CN
    st.markdown("---")
    st.subheader(NEXT_STEP_SUGGESTIONS_CN["title"])
    _render_pdf_next_step(project_dir)


def _render_pdf_next_step(project_dir: Path) -> None:
    """Render next-step suggestion for PDF manager page."""
    from ui.i18n import NEXT_STEP_SUGGESTIONS_CN

    results_path = project_dir / "10_ai_reading" / "full_text_acquisition_results.xlsx"
    ai_dir = project_dir / "10_ai_reading"
    has_prompts = bool(list((ai_dir / "prompt_batches").glob("batch_*_prompt.md")) if (ai_dir / "prompt_batches").exists() else [])
    has_outputs = bool(list((ai_dir / "ai_outputs").glob("batch_*_output.json")) if (ai_dir / "ai_outputs").exists() else [])

    if has_outputs:
        st.success(f"✅ {NEXT_STEP_SUGGESTIONS_CN['ready_for_analysis']}")
    elif has_prompts:
        st.info(f"📋 {NEXT_STEP_SUGGESTIONS_CN['need_ai_reading']}")
    elif results_path.exists():
        st.info(f"📋 {NEXT_STEP_SUGGESTIONS_CN['need_ai_reading']}")
    else:
        st.info(f"📄 {NEXT_STEP_SUGGESTIONS_CN['need_full_text']}")
