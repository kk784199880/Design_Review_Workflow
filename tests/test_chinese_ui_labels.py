"""
Tests for Chinese UI labels across the Streamlit app.

Verifies that:
  1. streamlit_app.py page title is Chinese
  2. Page config shows Chinese title
  3. Empty project messages are Chinese
  4. Components use Chinese defaults
  5. Progress tracker uses Chinese labels
  6. Status badge uses Chinese labels
  7. Project selector uses Chinese defaults
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


class TestStreamlitAppConfig:
    def test_page_title_is_chinese(self):
        """streamlit_app.py page_title should be Chinese."""
        app_path = Path(__file__).resolve().parent.parent / "streamlit_app.py"
        content = app_path.read_text(encoding="utf-8")

        assert 'page_title="设计学文献综述工作台"' in content or \
               "page_title='设计学文献综述工作台'" in content or \
               'page_title="设计学文献综述工作台"' in content.replace('"', "'") or \
               '设计学文献综述工作台' in content

    def test_sidebar_has_chinese_title(self):
        app_path = Path(__file__).resolve().parent.parent / "streamlit_app.py"
        content = app_path.read_text(encoding="utf-8")

        assert "设计学文献综述工作台" in content
        assert "从文献检索到综述写作的人机协同工具" in content

    def test_navigation_labels_are_chinese(self):
        app_path = Path(__file__).resolve().parent.parent / "streamlit_app.py"
        content = app_path.read_text(encoding="utf-8")

        chinese_pages = [
            "项目总览", "新建综述项目", "文献检索进度",
            "文献库管理", "PDF与开放获取管理", "AI精读工作台",
            "文献分析结果", "综述写作工作台", "系统设置",
        ]
        for page in chinese_pages:
            assert page in content, f"Missing Chinese nav label: {page}"


class TestComponentChineseDefaults:
    def test_project_selector_default_label_chinese(self):
        comp_path = Path(__file__).resolve().parent.parent / "ui" / "components" / "project_selector.py"
        content = comp_path.read_text(encoding="utf-8")

        assert '选择项目' in content

    def test_project_selector_empty_message_chinese(self):
        comp_path = Path(__file__).resolve().parent.parent / "ui" / "components" / "project_selector.py"
        content = comp_path.read_text(encoding="utf-8")

        assert '暂无项目' in content

    def test_progress_tracker_uses_chinese_stage_labels(self):
        comp_path = Path(__file__).resolve().parent.parent / "ui" / "components" / "progress_tracker.py"
        content = comp_path.read_text(encoding="utf-8")

        assert "项目已创建" in content
        assert "PRISMA流程已生成" in content
        assert "AI精读结果已导入" in content
        assert "流程进度" in content

    def test_status_badge_uses_chinese_labels(self):
        comp_path = Path(__file__).resolve().parent.parent / "ui" / "components" / "status_badge.py"
        content = comp_path.read_text(encoding="utf-8")

        # Should import from i18n
        assert "from ui.i18n import" in content or "STATUS_CN" in content

    def test_file_viewer_chinese_messages(self):
        comp_path = Path(__file__).resolve().parent.parent / "ui" / "components" / "file_viewer.py"
        content = comp_path.read_text(encoding="utf-8")

        assert "文件尚未生成" in content

    def test_editable_table_chinese_labels(self):
        comp_path = Path(__file__).resolve().parent.parent / "ui" / "components" / "editable_table.py"
        content = comp_path.read_text(encoding="utf-8")

        assert "搜索题名/摘要关键词" in content or "搜索题名" in content
        assert "暂无数据" in content


class TestDashboardChinese:
    def test_dashboard_title_chinese(self):
        page = Path(__file__).resolve().parent.parent / "ui" / "pages" / "dashboard.py"
        content = page.read_text(encoding="utf-8")

        assert "研究流程总控台" in content

    def test_dashboard_empty_project_message_chinese(self):
        page = Path(__file__).resolve().parent.parent / "ui" / "pages" / "dashboard.py"
        content = page.read_text(encoding="utf-8")

        assert "暂无项目" in content or "使用流程" in content

    def test_dashboard_metric_labels_chinese(self):
        page = Path(__file__).resolve().parent.parent / "ui" / "pages" / "dashboard.py"
        content = page.read_text(encoding="utf-8")

        assert "项目总数" in content


class TestNewProjectChinese:
    def test_new_project_title_chinese(self):
        page = Path(__file__).resolve().parent.parent / "ui" / "pages" / "new_project.py"
        content = page.read_text(encoding="utf-8")

        assert "新建综述项目" in content

    def test_new_project_buttons_chinese(self):
        page = Path(__file__).resolve().parent.parent / "ui" / "pages" / "new_project.py"
        content = page.read_text(encoding="utf-8")

        assert "仅创建项目" in content
        assert "生成检索策略" in content
        assert "开始完整真实检索" in content

    def test_new_project_form_labels_chinese(self):
        page = Path(__file__).resolve().parent.parent / "ui" / "pages" / "new_project.py"
        content = page.read_text(encoding="utf-8")

        assert "研究方向关键词" in content
        assert "综述类型" in content
        assert "起始年份" in content


class TestAIReadingChinese:
    def test_ai_reading_title_chinese(self):
        page = Path(__file__).resolve().parent.parent / "ui" / "pages" / "ai_reading_workspace.py"
        content = page.read_text(encoding="utf-8")

        assert "AI精读工作台" in content

    def test_ai_reading_readiness_chinese(self):
        page = Path(__file__).resolve().parent.parent / "ui" / "pages" / "ai_reading_workspace.py"
        content = page.read_text(encoding="utf-8")

        assert "可进行人工AI精读" in content
        assert "可进入正文写作" in content

    def test_ai_reading_batch_table_chinese(self):
        page = Path(__file__).resolve().parent.parent / "ui" / "pages" / "ai_reading_workspace.py"
        content = page.read_text(encoding="utf-8")

        assert "批次" in content
        assert "提示词" in content
        assert "查看提示词" in content
        assert "粘贴AI输出" in content
