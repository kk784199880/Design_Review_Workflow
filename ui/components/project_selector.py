"""Reusable project selector dropdown. Used on 6+ pages.

Stores the selected project path in st.session_state["selected_project"]
so all pages can read from the same project.
"""

from pathlib import Path
from typing import Optional

import streamlit as st

from ui.ui_utils import discover_projects


def project_selector(
    label: str = "选择项目",
    key: str = "project_selector",
) -> Optional[Path]:
    """Render a dropdown populated with discovered projects.

    Returns:
        Path to selected project directory, or None if no projects exist.
    """
    projects = discover_projects()

    if not projects:
        st.info("暂无项目，请先在 **新建综述项目** 中创建。")
        if "selected_project" in st.session_state:
            del st.session_state["selected_project"]
        return None

    # Build options with modification time for disambiguation
    options = {}
    for p in projects:
        label_text = f"{p['name']} — {p['topic']} [{p['last_modified']}]"
        options[label_text] = p["path"]

    option_labels = list(options.keys())

    # Decide default: prefer session state, then first (most recently modified)
    state_key = f"{key}_value"
    if "selected_project" in st.session_state and st.session_state["selected_project"] is not None:
        # Find the matching option label
        saved_path = st.session_state["selected_project"]
        for lbl, pth in options.items():
            if pth == saved_path:
                if state_key not in st.session_state:
                    st.session_state[state_key] = lbl
                break
        else:
            # Path no longer exists, reset
            if state_key not in st.session_state:
                st.session_state[state_key] = option_labels[0]
            elif st.session_state[state_key] not in options:
                st.session_state[state_key] = option_labels[0]
    elif state_key not in st.session_state:
        st.session_state[state_key] = option_labels[0]

    # Guard against stale session state value
    if st.session_state[state_key] not in options:
        st.session_state[state_key] = option_labels[0]

    idx = option_labels.index(st.session_state[state_key])

    selected = st.selectbox(
        label,
        options=option_labels,
        index=idx,
        key=key,
    )

    st.session_state[state_key] = selected
    project_path = options.get(selected)

    # Store shared selected_project for cross-page consistency
    if project_path is not None:
        st.session_state["selected_project"] = project_path

    # Show file details for the selected project
    if project_path is not None:
        _show_project_file_details(project_path)

    return project_path


def get_selected_project_path() -> Optional[Path]:
    """Return the currently selected project path from session state."""
    return st.session_state.get("selected_project")


def _show_project_file_details(project_dir: Path) -> None:
    """Show key file modification times for the selected project."""
    pool_dir = project_dir / "07_candidate_pools"
    files_to_check = [
        ("final_candidate_pool.xlsx", "最终候选文献池"),
        ("ai_reading_pool.xlsx", "AI精读文献池"),
        ("manual_review_pool.xlsx", "人工复核文献池"),
        ("excluded_pool.xlsx", "已排除文献池"),
    ]
    status_file = project_dir / "project_status.json"

    with st.expander("当前项目文件详情", expanded=False):
        st.caption(f"**项目路径**：`{project_dir}`")
        if status_file.exists():
            import datetime
            mtime = datetime.datetime.fromtimestamp(status_file.stat().st_mtime)
            st.caption(f"**project_status.json 修改时间**：{mtime.strftime('%Y-%m-%d %H:%M:%S')}")
        for filename, label in files_to_check:
            fpath = pool_dir / filename
            if fpath.exists():
                import datetime
                mtime = datetime.datetime.fromtimestamp(fpath.stat().st_mtime)
                st.caption(f"**{label}** ({filename})：{mtime.strftime('%Y-%m-%d %H:%M:%S')}")
            else:
                st.caption(f"**{label}** ({filename})：文件不存在")
