"""Markdown / code file viewer for reports and prompts."""

from pathlib import Path
from typing import Optional

import streamlit as st
import pandas as pd

from ui.ui_utils import safe_load_md, safe_load_excel


def render_file_viewer(filepath: Optional[Path], language: str = "markdown") -> None:
    """Render a file's content in Streamlit.

    Supports .md, .txt (rendered as markdown),
    .xlsx (rendered as dataframe),
    .json (rendered as code block),
    .svg (rendered as image),
    .png/.jpg (rendered as image).

    Args:
        filepath: Path to the file to display.
        language: Language hint for code blocks (only for .json/.txt).
    """
    if filepath is None or not filepath.exists():
        st.info("文件尚未生成。")
        return

    suffix = filepath.suffix.lower()

    if suffix in (".md", ".txt"):
        content = safe_load_md(filepath)
        if content:
            st.markdown(content)
        else:
            st.info("文件为空。")

    elif suffix in (".xlsx",):
        df = safe_load_excel(filepath)
        if df is not None:
            st.dataframe(df, use_container_width=True)
        else:
            st.warning("无法读取Excel文件。")

    elif suffix in (".json",):
        content = safe_load_md(filepath)
        if content:
            st.code(content, language="json")
        else:
            st.info("文件为空。")

    elif suffix in (".svg",):
        content = safe_load_md(filepath)
        if content:
            st.image(str(filepath))

    elif suffix in (".png", ".jpg", ".jpeg", ".gif"):
        st.image(str(filepath))

    elif suffix in (".py",):
        content = safe_load_md(filepath)
        if content:
            st.code(content, language="python")

    else:
        content = safe_load_md(filepath)
        if content:
            st.text(content)
