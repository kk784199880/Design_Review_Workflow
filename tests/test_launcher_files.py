"""
Tests for Windows launcher and documentation files.

Covers:
  1. 启动文献综述工作台.bat exists and has required content
  2. 安装依赖.bat exists and has required content
  3. 快速开始_中文.md exists and has required sections
  4. README_中文.md exists and has required sections
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class TestLauncherBat:
    def test_file_exists(self):
        path = PROJECT_ROOT / "启动文献综述工作台.bat"
        assert path.exists(), f"Launcher .bat not found at {path}"

    def test_has_python_check(self):
        path = PROJECT_ROOT / "启动文献综述工作台.bat"
        content = path.read_text(encoding="utf-8")
        assert "python" in content.lower()
        assert "streamlit" in content

    def test_has_chinese_error_messages(self):
        path = PROJECT_ROOT / "启动文献综述工作台.bat"
        content = path.read_text(encoding="utf-8")
        assert "错误" in content or "提示" in content

    def test_has_streamlit_run_command(self):
        path = PROJECT_ROOT / "启动文献综述工作台.bat"
        content = path.read_text(encoding="utf-8")
        assert "streamlit run streamlit_app.py" in content

    def test_title_is_chinese(self):
        path = PROJECT_ROOT / "启动文献综述工作台.bat"
        content = path.read_text(encoding="utf-8")
        assert "设计学文献综述工作台" in content

    def test_has_pause_at_end(self):
        path = PROJECT_ROOT / "启动文献综述工作台.bat"
        content = path.read_text(encoding="utf-8")
        assert "pause" in content.lower()


class TestInstallBat:
    def test_file_exists(self):
        path = PROJECT_ROOT / "安装依赖.bat"
        assert path.exists(), f"Install .bat not found at {path}"

    def test_has_pip_install(self):
        path = PROJECT_ROOT / "安装依赖.bat"
        content = path.read_text(encoding="utf-8")
        assert "pip install" in content
        assert "requirements.txt" in content

    def test_has_chinese_messages(self):
        path = PROJECT_ROOT / "安装依赖.bat"
        content = path.read_text(encoding="utf-8")
        assert "依赖" in content

    def test_has_pause_at_end(self):
        path = PROJECT_ROOT / "安装依赖.bat"
        content = path.read_text(encoding="utf-8")
        assert "pause" in content.lower()


class TestQuickStartCN:
    def test_file_exists(self):
        path = PROJECT_ROOT / "快速开始_中文.md"
        assert path.exists(), f"快速开始_中文.md not found at {path}"

    def test_has_required_sections(self):
        path = PROJECT_ROOT / "快速开始_中文.md"
        content = path.read_text(encoding="utf-8")

        required_sections = [
            "系统用途",
            "首次使用",
            "新建综述",
            "检索文献",
            "AI 精读",
            "常见问题",
        ]
        for section in required_sections:
            assert section in content, f"Missing section: {section}"

    def test_has_install_instructions(self):
        path = PROJECT_ROOT / "快速开始_中文.md"
        content = path.read_text(encoding="utf-8")
        assert "安装依赖" in content or "pip install" in content

    def test_has_usage_flow(self):
        path = PROJECT_ROOT / "快速开始_中文.md"
        content = path.read_text(encoding="utf-8")
        assert "新建综述项目" in content or "创建" in content


class TestReadmeCN:
    def test_file_exists(self):
        path = PROJECT_ROOT / "README_中文.md"
        assert path.exists(), f"README_中文.md not found at {path}"

    def test_has_project_title(self):
        path = PROJECT_ROOT / "README_中文.md"
        content = path.read_text(encoding="utf-8")
        assert "设计学文献综述工作台" in content

    def test_describes_all_pages(self):
        path = PROJECT_ROOT / "README_中文.md"
        content = path.read_text(encoding="utf-8")

        pages = ["项目总览", "文献库管理", "AI精读工作台", "系统设置"]
        for page in pages:
            assert page in content, f"README missing page description: {page}"

    def test_has_workflow_description(self):
        path = PROJECT_ROOT / "README_中文.md"
        content = path.read_text(encoding="utf-8")
        assert "检索" in content and "筛选" in content

    def test_has_version_info(self):
        path = PROJECT_ROOT / "README_中文.md"
        content = path.read_text(encoding="utf-8")
        assert "v0.4.3" in content or "v0.4" in content

    def test_has_project_structure(self):
        path = PROJECT_ROOT / "README_中文.md"
        content = path.read_text(encoding="utf-8")
        assert "streamlit_app.py" in content or "项目结构" in content


class TestI18nModuleExists:
    def test_i18n_file_exists(self):
        path = PROJECT_ROOT / "ui" / "i18n.py"
        assert path.exists(), f"ui/i18n.py not found at {path}"

    def test_i18n_exports_language(self):
        sys.path.insert(0, str(PROJECT_ROOT))
        import ui.i18n as i18n
        assert hasattr(i18n, "language")
        assert i18n.language == "zh_CN"
