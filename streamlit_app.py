"""
Design Review Workbench — 设计学文献综述工作台 v0.4.7

Usage:
    streamlit run streamlit_app.py
"""

import importlib

import streamlit as st

st.set_page_config(
    page_title="设计学文献综述工作台",
    page_icon=":books:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Page registry — internal keys unchanged, display names in Chinese
PAGES = {
    "项目总览":           ("ui.pages.dashboard",             "dashboard"),
    "新建综述项目":       ("ui.pages.new_project",           "new_project"),
    "文献检索进度":       ("ui.pages.search_pipeline",       "search_pipeline"),
    "文献库管理":         ("ui.pages.literature_manager",    "literature_manager"),
    "PDF与开放获取管理":  ("ui.pages.pdf_manager",           "pdf_manager"),
    "AI精读工作台":       ("ui.pages.ai_reading_workspace",  "ai_reading_workspace"),
    "文献分析结果":       ("ui.pages.analysis_viewer",       "analysis_viewer"),
    "综述写作工作台":     ("ui.pages.writing_workspace",     "writing_workspace"),
    "系统设置":           ("ui.pages.settings",              "settings"),
}


def _route_to_page(label: str) -> None:
    """Import and render the selected page."""
    module_path, func_prefix = PAGES[label]
    mod = importlib.import_module(module_path)
    func = getattr(mod, f"{func_prefix}_page")
    func()


# Sidebar — Chinese
with st.sidebar:
    st.markdown("## 设计学文献综述工作台")
    st.markdown("*v0.4.7*")

    page = st.radio(
        "导航",
        options=list(PAGES.keys()),
        label_visibility="collapsed",
    )

    st.markdown("---")

    # System diagnostics (always available, shows key info)
    with st.expander("系统诊断", expanded=False):
        import os
        import datetime
        from pathlib import Path

        st.caption(f"**当前运行目录**：`{os.getcwd()}`")
        st.caption(f"**当前入口文件**：`{Path(__file__).resolve()}`")
        st.caption(f"**当前版本**：v0.4.7")

        new_project_path = Path(__file__).resolve().parent / "ui" / "pages" / "new_project.py"
        if new_project_path.exists():
            mtime = datetime.datetime.fromtimestamp(new_project_path.stat().st_mtime)
            st.caption(f"**新建项目页文件**：`{new_project_path.name}`（修改时间：{mtime.strftime('%Y-%m-%d %H:%M:%S')}）")

            # Feature detection
            content = new_project_path.read_text(encoding="utf-8")
            has_ft_strategy = "FULL_TEXT_STRATEGY_CN" in content
            has_topic_presets = "TOPIC_PRESETS_CN" in content
            has_test_search = "先测试检索10篇" in content
            has_full_text_acq = "enable_full_text_acq" in content
            st.caption(f"**检测到全自动全文获取选项**：{'✅ 是' if has_full_text_acq else '❌ 否'}")
            st.caption(f"**检测到主题预设**：{'✅ 是' if has_topic_presets else '❌ 否'}")
            st.caption(f"**检测到先测试检索10篇按钮**：{'✅ 是' if has_test_search else '❌ 否'}")
            st.caption(f"**检测到全文获取策略**：{'✅ 是' if has_ft_strategy else '❌ 否'}")
        else:
            st.caption("**新建项目页文件**：❌ 未找到！")

    st.markdown("---")
    st.caption("从文献检索到综述写作的人机协同工具")
    st.caption("")
    st.caption("Design Review Workflow v0.4.7")

# Main content
_route_to_page(page)
