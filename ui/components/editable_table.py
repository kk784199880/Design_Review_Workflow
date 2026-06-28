"""Data table wrapper with column filters and optional save-to-Excel."""

from pathlib import Path
from typing import List, Optional

import pandas as pd
import streamlit as st

from ui.i18n import COLUMN_CN, FILTER_CN


def render_data_table(
    df: pd.DataFrame,
    key: str = "data_table",
    filter_columns: Optional[List[str]] = None,
    page_size: int = 50,
    height: int = 600,
    editable_path: Optional[Path] = None,
) -> pd.DataFrame:
    """Render a filterable, pageable dataframe.

    Args:
        df: DataFrame to display.
        key: Unique key for Streamlit widget state.
        filter_columns: Columns to show filter dropdowns for.
        page_size: Rows per page.
        height: Table height in pixels.
        editable_path: If provided, show a save button that writes the
                       current view to this Excel path.

    Returns:
        The filtered DataFrame (for further processing).
    """
    if df is None or df.empty:
        st.info("暂无数据。")
        return df

    # --- Text search ---
    search = st.text_input("搜索题名/摘要关键词", key=f"{key}_search")
    if search:
        mask = pd.Series(False, index=df.index)
        text_cols = [c for c in df.columns if c.lower() in (
            "title", "abstract", "authors", "keywords", "journal", "doi"
        )]
        for col in text_cols:
            if col in df.columns:
                mask |= df[col].astype(str).str.contains(search, case=False, na=False)
        df = df[mask]

    # --- Column filters ---
    if filter_columns:
        filter_cols_st = st.columns(min(len(filter_columns), 4))
        for i, col_name in enumerate(filter_columns):
            if col_name not in df.columns:
                continue
            with filter_cols_st[i % 4]:
                unique_vals = ["全部"] + sorted(df[col_name].dropna().astype(str).unique().tolist())
                display_name = COLUMN_CN.get(col_name, col_name)
                selected = st.selectbox(
                    f"筛选：{display_name}",
                    options=unique_vals,
                    key=f"{key}_filter_{col_name}",
                )
                if selected != "全部":
                    df = df[df[col_name].astype(str) == selected]

    # --- Stats bar ---
    st.caption(f"共 {len(df)} 条记录")

    # --- DataFrame ---
    st.dataframe(df, use_container_width=True, height=height)

    # --- Optional export ---
    if editable_path:
        if st.button("导出当前筛选结果", key=f"{key}_export"):
            df.to_excel(editable_path, index=False)
            st.success(f"已保存至 {editable_path}")

    return df
