"""Page 7: 文献分析结果 — PRISMA flow, charts, and synthesis matrices."""

from pathlib import Path

import streamlit as st

from ui.ui_utils import find_file, safe_load_excel, safe_load_md, find_all_files
from ui.components.project_selector import project_selector
from ui.components.file_viewer import render_file_viewer


def analysis_viewer_page():
    """Display PRISMA flow, charts, and synthesis matrices."""
    st.title("文献分析结果")
    st.caption("查看 PRISMA 流程图、出版物图表与综合矩阵。")

    project_dir = project_selector()
    if project_dir is None:
        return

    analysis_dir = project_dir / "06_analysis"
    ai_dir = project_dir / "10_ai_reading"

    tab_names = [
        "PRISMA流程",
        "图表与可视化",
        "描述性统计",
        "主题综合矩阵",
        "方法矩阵",
        "理论/框架矩阵",
        "研究不足矩阵",
        "未来研究议程",
        "设计学相关性",
        "证据索引",
    ]
    tabs = st.tabs(tab_names)

    # --- Tab 1: PRISMA ---
    with tabs[0]:
        st.subheader("PRISMA 2020 流程图（系统综述筛选流程标准）")
        prisma_svg = find_file(analysis_dir, "real_prisma_flow.svg", "prisma_flow.svg")
        if prisma_svg:
            st.image(str(prisma_svg))
        else:
            st.info("PRISMA流程图尚未生成。")

        prisma_xlsx = find_file(analysis_dir, "real_prisma_counts.xlsx", "prisma_counts.xlsx")
        if prisma_xlsx:
            df = safe_load_excel(prisma_xlsx)
            if df is not None:
                st.dataframe(df, use_container_width=True)

        prisma_md = find_file(analysis_dir, "real_prisma_flow.md", "prisma_flow.md")
        if prisma_md:
            with st.expander("PRISMA报告"):
                render_file_viewer(prisma_md)

    # --- Tab 2: Charts ---
    with tabs[1]:
        st.subheader("出版物图表与可视化")

        figures_dir = analysis_dir / "figures"
        figure_files = find_all_files(figures_dir, "*.png") if figures_dir.exists() else []

        if figure_files:
            cols = st.columns(2)
            for i, fig_path in enumerate(figure_files):
                with cols[i % 2]:
                    st.image(str(fig_path), caption=fig_path.name)
                    with open(fig_path, "rb") as f:
                        st.download_button(
                            f"下载 {fig_path.name}",
                            data=f,
                            file_name=fig_path.name,
                            mime="image/png",
                            key=f"dl_{fig_path.name}",
                        )
        else:
            st.info("图表尚未生成。")

    # --- Tab 3: Statistics ---
    with tabs[2]:
        st.subheader("描述性统计")

        stats_path = find_file(analysis_dir, "descriptive_statistics.xlsx")
        if stats_path:
            df = safe_load_excel(stats_path)
            if df is not None:
                st.dataframe(df, use_container_width=True)
            # Try reading individual sheets
            try:
                import pandas as pd
                xl = pd.ExcelFile(stats_path)
                for sheet in xl.sheet_names:
                    with st.expander(f"工作表：{sheet}"):
                        sheet_df = pd.read_excel(stats_path, sheet_name=sheet)
                        st.dataframe(sheet_df, use_container_width=True)
            except Exception:
                pass
        else:
            st.info("描述性统计数据尚未生成。")

        # Classification matrix
        class_path = find_file(analysis_dir, "real_classification_matrix.xlsx", "classification_matrix.xlsx")
        if class_path:
            with st.expander("分类矩阵"):
                render_file_viewer(class_path)

    # --- Tabs 4-10: Synthesis Matrices ---
    matrix_tabs = [
        ("主题综合矩阵", "theme_synthesis_matrix.xlsx"),
        ("方法矩阵", "method_matrix.xlsx"),
        ("理论/框架矩阵", "theory_framework_matrix.xlsx"),
        ("研究不足矩阵", "research_gap_matrix.xlsx"),
        ("未来研究议程", "future_agenda_matrix.xlsx"),
        ("设计学相关性", "design_relevance_matrix.xlsx"),
        ("证据索引", "evidence_index.xlsx"),
    ]

    for tab_idx, (title, filename) in enumerate(matrix_tabs):
        with tabs[tab_idx + 3]:
            st.subheader(title)

            matrix_path = ai_dir / "synthesis_matrices" / filename
            if matrix_path.exists():
                df = safe_load_excel(matrix_path)
                if df is not None:
                    st.caption(f"共 {len(df)} 行")
                    st.dataframe(df, use_container_width=True, height=500)
                    # Download button
                    with open(matrix_path, "rb") as f:
                        st.download_button(
                            f"下载 {filename}",
                            data=f,
                            file_name=filename,
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            key=f"dl_{filename}",
                        )
                else:
                    st.info("矩阵为空。")
            else:
                st.info("矩阵尚未生成，请先导入AI精读结果。")

    # --- Evidence Map ---
    st.markdown("---")
    st.subheader("章节证据映射")

    evidence_path = ai_dir / "revised_outline" / "section_evidence_map.xlsx"
    if evidence_path.exists():
        df = safe_load_excel(evidence_path)
        if df is not None:
            st.dataframe(df, use_container_width=True, height=300)
    else:
        st.info("证据映射尚未生成。")
