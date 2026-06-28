"""Page 4: 文献库管理 — view and filter candidate pools."""

from pathlib import Path
from typing import Optional

import pandas as pd
import streamlit as st

from ui.ui_utils import find_file, safe_load_excel, find_all_files
from ui.components.project_selector import project_selector
from ui.components.metric_cards import render_metric_row
from ui.components.data_consistency_checker import render_consistency_check
from ui.i18n import COLUMN_CN

POOL_TABS = [
    ("全部文献", ["03_metadata_cleaned/real_quality_literature_matrix.xlsx", "03_metadata_cleaned/real_literature_matrix.xlsx", "03_metadata_cleaned/quality_literature_matrix.xlsx"]),
    ("最终候选文献池", ["07_candidate_pools/final_candidate_pool.xlsx"]),
    ("AI精读文献池", ["07_candidate_pools/ai_reading_pool.xlsx"]),
    ("人工复核文献池", ["07_candidate_pools/manual_review_pool.xlsx"]),
    ("已排除文献池", ["07_candidate_pools/excluded_pool.xlsx"]),
]

FILTER_COLUMNS = [
    "Relevance_Level",
    "Review_Theme",
    "Research_Method",
    "source_database",
    "open_access_status",
    "year",
]

FILTER_LABELS_CN = {
    "Relevance_Level": "相关性等级",
    "Review_Theme": "综述主题",
    "Research_Method": "研究方法",
    "source_database": "数据来源",
    "open_access_status": "开放获取状态",
    "year": "年份",
}


def literature_manager_page():
    """Display candidate pool data tables with filters."""
    st.title("文献库管理")
    st.caption("浏览、筛选和管理文献池。")

    project_dir = project_selector()
    if project_dir is None:
        return

    # --- Data consistency check ---
    render_consistency_check(project_dir)

    st.markdown("---")

    # --- Pool stats ---
    st.subheader("文献池概览")
    stats = _compute_pool_stats(project_dir)
    if stats:
        # Calculate subset verification
        final_count = stats.get("final", 0)
        ai_count = stats.get("ai_reading", 0)
        subset_ok = _verify_ai_subset(project_dir, final_count, ai_count)

        render_metric_row([
            {"label": "最终候选文献池", "value": final_count},
            {"label": "AI精读文献池", "value": f"{ai_count} (⊆最终:{'是' if subset_ok else '否'})"},
            {"label": "人工复核", "value": stats.get("manual", 0)},
            {"label": "已排除", "value": stats.get("excluded", 0)},
        ])

        # Pool relationship summary
        if not subset_ok:
            st.warning(
                "⚠️ AI精读文献池不是最终候选文献池的子集，请检查数据一致性。"
            )

    st.markdown("---")

    # --- Tabbed pool views ---
    tab_labels = [t[0] for t in POOL_TABS]
    tabs = st.tabs(tab_labels)

    for i, (label, paths) in enumerate(POOL_TABS):
        with tabs[i]:
            df = _load_pool(project_dir, paths)
            if df is not None and not df.empty:
                _render_pool_table(df, label, project_dir)
            else:
                st.info(f"{label}中暂无数据，请先运行完整流程。")


def _verify_ai_subset(project_dir: Path, final_count: int, ai_count: int) -> bool:
    """Verify that ai_reading_pool is a subset of final_candidate_pool."""
    if final_count == 0 or ai_count == 0:
        return True  # Can't verify with empty pools

    if ai_count > final_count:
        return False

    # Check actual overlap
    final_df = safe_load_excel(project_dir / "07_candidate_pools" / "final_candidate_pool.xlsx")
    ai_df = safe_load_excel(project_dir / "07_candidate_pools" / "ai_reading_pool.xlsx")

    if final_df is None or ai_df is None:
        return False

    # Count overlap by DOI
    overlap = 0
    if "doi" in final_df.columns and "doi" in ai_df.columns:
        final_dois = set(final_df["doi"].dropna().astype(str).str.lower())
        ai_dois = ai_df["doi"].dropna().astype(str).str.lower()
        overlap = sum(1 for d in ai_dois if d in final_dois)

    # If DOI overlap is low, try title
    if overlap < len(ai_df) and "title" in final_df.columns and "title" in ai_df.columns:
        final_titles = set(final_df["title"].dropna().astype(str).str.lower().str[:100])
        ai_titles = ai_df["title"].dropna().astype(str).str.lower().str[:100]
        title_overlap = sum(1 for t in ai_titles if t in final_titles)
        overlap = max(overlap, title_overlap)

    return overlap >= len(ai_df) * 0.9  # Allow for minor data differences


def _compute_pool_stats(project_dir: Path) -> dict:
    """Compute pool sizes from actual Excel files (not cached JSON)."""
    result = {}
    pool_paths = {
        "final": project_dir / "07_candidate_pools" / "final_candidate_pool.xlsx",
        "ai_reading": project_dir / "07_candidate_pools" / "ai_reading_pool.xlsx",
        "manual": project_dir / "07_candidate_pools" / "manual_review_pool.xlsx",
        "excluded": project_dir / "07_candidate_pools" / "excluded_pool.xlsx",
    }
    for key, path in pool_paths.items():
        if path.exists():
            try:
                df = pd.read_excel(path)
                result[key] = len(df)
            except Exception:
                result[key] = 0
        else:
            result[key] = 0
    return result


def _load_pool(project_dir: Path, paths: list) -> Optional[pd.DataFrame]:
    """Load a pool from the first available path."""
    for rel_path in paths:
        filepath = project_dir / rel_path
        if filepath.exists():
            return safe_load_excel(filepath)
    return None


def _render_pool_table(df: pd.DataFrame, pool_name: str, project_dir: Path) -> None:
    """Render a filterable pool table."""
    st.caption(f"{pool_name}共 {len(df)} 条记录")

    # Filters in a row
    available_filters = [c for c in FILTER_COLUMNS if c in df.columns]
    filter_cols_st = st.columns(min(len(available_filters), 6))

    filtered_df = df.copy()
    for i, col_name in enumerate(available_filters):
        with filter_cols_st[i % 6]:
            vals = filtered_df[col_name].dropna().astype(str).unique().tolist()
            vals_sorted = sorted(set(vals))
            display_name = FILTER_LABELS_CN.get(col_name, col_name)
            selected = st.selectbox(
                f"筛选：{display_name}",
                options=["全部"] + vals_sorted,
                key=f"lit_{pool_name}_{col_name}",
            )
            if selected != "全部":
                filtered_df = filtered_df[filtered_df[col_name].astype(str) == selected]

    # Search
    search = st.text_input("搜索题名/摘要关键词", key=f"lit_search_{pool_name}")
    if search:
        mask = pd.Series(False, index=filtered_df.index)
        for col in ["title", "abstract", "authors", "keywords"]:
            if col in filtered_df.columns:
                mask |= filtered_df[col].astype(str).str.contains(search, case=False, na=False)
        filtered_df = filtered_df[mask]

    st.caption(f"显示 {len(filtered_df)} 条记录（筛选自 {len(df)} 条）")

    # Column selector
    all_columns = list(filtered_df.columns)
    default_cols = [c for c in [
        "title", "authors", "year", "journal", "doi",
        "Relevance_Level", "Review_Theme", "Research_Method",
        "source_database", "ai_reading_priority", "open_access_status",
    ] if c in all_columns]
    selected_cols = st.multiselect(
        "显示列",
        options=all_columns,
        default=default_cols[:10],
        format_func=lambda x: COLUMN_CN.get(x, x),
        key=f"cols_{pool_name}",
    )

    display_df = filtered_df[selected_cols] if selected_cols else filtered_df
    st.dataframe(display_df, use_container_width=True, height=500)

    # Export button
    safe_name = pool_name.replace(" ", "_").replace("/", "_")
    export_path = project_dir / "07_candidate_pools" / f"exported_{safe_name}.xlsx"
    if st.button("导出当前筛选结果", key=f"export_{pool_name}"):
        display_df.to_excel(export_path, index=False)
        st.success(f"已保存至：{export_path}")
