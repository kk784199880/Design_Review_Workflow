"""Page 8: 综述写作工作台 — outline viewer and draft editor (placeholder)."""

from pathlib import Path

import streamlit as st

from ui.ui_utils import find_file, safe_load_md, get_project_root
from ui.components.project_selector import project_selector
from ui.components.file_viewer import render_file_viewer


CHAPTERS = [
    ("01_introduction", "1. 引言"),
    ("02_methodology", "2. 研究方法"),
    ("03_descriptive_overview", "3. 描述性概览"),
    ("04_thematic_synthesis", "4. 主题综合"),
    ("05_research_gaps", "5. 研究不足"),
    ("06_future_agenda", "6. 未来研究议程"),
    ("07_conclusion", "7. 结论"),
]


def writing_workspace_page():
    """Writing workspace: outline view, prompts, and draft editor."""
    st.title("综述写作工作台")
    st.caption("查看综述大纲、写作提示词和草稿编辑器。")
    st.info("本页面为预览版，完整写作功能计划于 v0.5 实现。")

    project_dir = project_selector()
    if project_dir is None:
        return

    ai_dir = project_dir / "10_ai_reading"
    writing_dir = project_dir / "07_writing"

    # --- Layout: chapter tree (left) + content (right) ---
    left, right = st.columns([1, 3])

    with left:
        st.subheader("章节")
        selected = st.radio(
            "选择章节",
            options=[c[1] for c in CHAPTERS],
            key="writing_chapter",
        )
        selected_key = None
        for key, label in CHAPTERS:
            if label == selected:
                selected_key = key
                break

    with right:
        if selected_key is None:
            st.info("请选择章节查看大纲和提示词。")
            return

        # Tabs for different views
        tab_outline, tab_prompt, tab_draft = st.tabs(["大纲", "写作提示词", "草稿"])

        with tab_outline:
            st.subheader(f"大纲：{selected}")
            outline_path = _find_outline(ai_dir, writing_dir, selected_key)
            if outline_path:
                render_file_viewer(outline_path)
            else:
                st.info("大纲尚未生成，请先导入AI精读结果。")

        with tab_prompt:
            st.subheader(f"写作提示词：{selected}")
            prompt_path = ai_dir / "writing_prompts" / f"{selected_key}_prompt.md"
            if prompt_path.exists():
                content = safe_load_md(prompt_path)
                st.markdown(content)
                # Copy button
                st.text_area("复制提示词", value=content, height=200, key=f"copy_{selected_key}")
            else:
                st.info("写作提示词尚未生成。")

        with tab_draft:
            st.subheader(f"草稿：{selected}")
            _render_draft_editor(project_dir, selected_key)

    # --- Quick links ---
    st.markdown("---")
    st.subheader("附加资源")

    evidence_path = ai_dir / "revised_outline" / "section_evidence_map.xlsx"
    if evidence_path.exists():
        with st.expander("章节证据映射"):
            render_file_viewer(evidence_path)

    # Outline EN
    outline_en = find_file(ai_dir, "revised_outline/revised_review_outline_en.md")
    if outline_en:
        with st.expander("完整大纲（英文）"):
            st.markdown(safe_load_md(outline_en))

    # Outline CN
    outline_cn = find_file(ai_dir, "revised_outline/revised_review_outline_cn.md")
    if outline_cn:
        with st.expander("完整大纲（中文）"):
            st.markdown(safe_load_md(outline_cn))


def _find_outline(ai_dir: Path, writing_dir: Path, chapter_key: str) -> Path | None:
    """Find the outline for a chapter."""
    # Try AI refined outline first
    outline_en = ai_dir / "revised_outline" / "revised_review_outline_en.md"
    if outline_en.exists():
        return outline_en

    # Fall back to original outline
    original = writing_dir / "review_outline_en.md"
    if original.exists():
        return original

    return None


def _render_draft_editor(project_dir: Path, chapter_key: str) -> None:
    """Render draft text editor and save/load functionality."""
    workspace_dir = project_dir / "11_writing_workspace" / "drafts"
    workspace_dir.mkdir(parents=True, exist_ok=True)

    draft_path = workspace_dir / f"{chapter_key}.md"

    # Load existing draft
    existing = ""
    if draft_path.exists():
        existing = safe_load_md(draft_path)

    # Load writing prompt for context
    prompt_path = project_dir / "10_ai_reading" / "writing_prompts" / f"{chapter_key}_prompt.md"
    prompt_text = ""
    if prompt_path.exists():
        prompt_text = safe_load_md(prompt_path)

    # Editor
    draft_content = st.text_area(
        "草稿内容（Markdown）",
        value=existing or _get_placeholder_text(chapter_key, prompt_text),
        height=400,
        key=f"draft_{chapter_key}",
    )

    col_save, col_load, col_export = st.columns(3)

    with col_save:
        if st.button("保存草稿", key=f"save_{chapter_key}", type="primary"):
            draft_path.write_text(draft_content, encoding="utf-8")
            st.success(f"已保存至：{draft_path}")

    with col_load:
        if draft_path.exists():
            if st.button("重新加载草稿", key=f"load_{chapter_key}"):
                st.info("草稿已从文件重新加载。")

    with col_export:
        export_dir = project_dir / "11_writing_workspace" / "exports"
        export_dir.mkdir(parents=True, exist_ok=True)
        export_path = export_dir / f"{chapter_key}.md"
        if st.button("导出Markdown", key=f"export_{chapter_key}"):
            export_path.write_text(draft_content, encoding="utf-8")
            st.success(f"已导出至：{export_path}")


def _get_placeholder_text(chapter_key: str, prompt_text: str) -> str:
    """Generate placeholder text for a chapter draft."""
    chapter_labels = {
        "01_introduction": "引言",
        "02_methodology": "研究方法",
        "03_descriptive_overview": "描述性概览",
        "04_thematic_synthesis": "主题综合",
        "05_research_gaps": "研究不足",
        "06_future_agenda": "未来研究议程",
        "07_conclusion": "结论",
    }
    label = chapter_labels.get(chapter_key, chapter_key)
    return f"# {label}\n\n*在此编写您的草稿。写作提示词已从AI精读工作台加载，供参考。*\n\n"
