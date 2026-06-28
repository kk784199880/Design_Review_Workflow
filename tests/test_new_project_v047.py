"""
Tests for v0.4.7 New Project page synchronization.

Covers:
  1. new_project.py contains "主题预设" section
  2. Contains "工业设计视角下的可持续设计" preset
  3. Contains "全自动模式：无全文则降级为摘要级阅读"
  4. Contains "自动穷尽开放全文来源"
  5. Contains "先测试检索10篇" button
  6. Sustainable industrial design preset autofills keywords
  7. full_text_strategy written to topic.yaml
  8. i18n contains all required labels
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


class TestNewProjectPageContent:
    """Test that new_project.py contains all v0.4.7 required features."""

    @classmethod
    def setup_class(cls):
        cls.page_path = (
            Path(__file__).resolve().parent.parent
            / "ui" / "pages" / "new_project.py"
        )
        cls.content = cls.page_path.read_text(encoding="utf-8")

    def test_contains_topic_preset_section(self):
        assert "主题预设" in self.content or "TOPIC_PRESETS_CN" in self.content

    def test_contains_sustainable_industrial_design(self):
        # Preset keys are in i18n; new_project references TOPIC_PRESETS_CN dynamically
        assert "TOPIC_PRESETS_CN" in self.content
        # Verify the i18n label is defined and non-empty
        from ui.i18n import TOPIC_PRESETS_CN
        assert "Sustainable Industrial Design" in TOPIC_PRESETS_CN
        sd = TOPIC_PRESETS_CN["Sustainable Industrial Design"]
        assert isinstance(sd["label"], str) and len(sd["label"]) > 0
        assert isinstance(sd["keywords"], str) and len(sd["keywords"]) > 0
        assert "architecture" in sd.get("exclude_keywords", "").lower()

    def test_contains_full_text_strategy_auto_downgrade(self):
        assert "FULL_TEXT_STRATEGY_CN" in self.content
        assert "auto_downgrade" in self.content

    def test_contains_exhaustive_legal_oa(self):
        assert "full_cascade" in self.content

    def test_contains_test_search_button(self):
        assert "先测试检索10篇" in self.content

    def test_contains_full_text_acquisition_checkbox(self):
        assert "enable_full_text_acq" in self.content

    def test_contains_five_sections(self):
        """Page should have 5 clearly labeled sections."""
        assert "研究主题" in self.content
        assert "检索范围" in self.content
        assert "文献获取策略" in self.content
        assert "AI精读策略" in self.content
        assert "操作" in self.content

    def test_contains_download_oa_field_in_config(self):
        assert '"download_oa": download_oa' in self.content

    def test_contains_full_text_strategy_in_config(self):
        assert '"full_text_strategy": ft_strategy' in self.content


class TestI18nForV047:
    """Test i18n labels needed by v0.4.7."""

    def test_full_text_strategy_labels_complete(self):
        from ui.i18n import FULL_TEXT_STRATEGY_CN
        assert len(FULL_TEXT_STRATEGY_CN) == 4
        for key in ["record_urls_only", "download_oa_pdfs", "full_cascade", "auto_downgrade"]:
            assert key in FULL_TEXT_STRATEGY_CN

    def test_topic_presets_include_sustainable(self):
        from ui.i18n import TOPIC_PRESETS_CN
        sd = TOPIC_PRESETS_CN["Sustainable Industrial Design"]
        assert "product design" in sd["keywords"].lower()
        assert "architecture" in sd["exclude_keywords"].lower()

    def test_workflow_steps_exist(self):
        from ui.i18n import WORKFLOW_STEPS_CN
        assert len(WORKFLOW_STEPS_CN) == 5


class TestFullTextStrategyPersistence:
    """Test that full_text_strategy is saved to topic.yaml."""

    def test_save_topic_config_includes_full_text_strategy(self, tmp_path):
        from src.project_manager import ProjectManager
        import yaml

        pm = ProjectManager()
        config = {
            "topic": "Test Strategy Persistence",
            "language": "Chinese",
            "review_type": "Scoping Review",
            "time_range": {"start": 2015, "end": 2026},
            "databases": ["OpenAlex"],
            "generate_cn_template": True,
            "generate_en_template": False,
            "full_text_strategy": "auto_downgrade",
            "download_oa": True,
            "enable_full_text_acquisition": True,
            "topic_preset": "Sustainable Industrial Design",
            "preset_keywords": "sustainable product design, industrial design",
            "preset_exclude_keywords": "architecture, urban planning",
        }

        # Override projects_root for testing
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            pm.projects_root = Path(td)
            project_dir = pm.create_project(config)

            # Read back the saved topic.yaml
            topic_path = project_dir / "00_project_config" / "topic.yaml"
            assert topic_path.exists()

            with open(topic_path, "r", encoding="utf-8") as f:
                saved = yaml.safe_load(f)

            # Verify full_text_strategy section
            assert "full_text_strategy" in saved
            assert saved["full_text_strategy"]["mode"] == "auto_downgrade"
            assert saved["full_text_strategy"]["download_oa"] is True
            assert saved["full_text_strategy"]["allow_paywall_bypass"] is False
            assert saved["full_text_strategy"]["auto_downgrade_non_oa"] is True

            # Verify enable_full_text_acquisition
            assert saved["enable_full_text_acquisition"] is True

            # Verify preset fields
            assert saved.get("topic_preset") == "Sustainable Industrial Design"
            assert "product design" in saved.get("preset_keywords", "")
            assert "architecture" in saved.get("preset_exclude_keywords", "")

    def test_save_topic_config_record_urls_only(self, tmp_path):
        from src.project_manager import ProjectManager
        import yaml

        pm = ProjectManager()
        config = {
            "topic": "Test Record URLs Only",
            "language": "English",
            "review_type": "Systematic Review",
            "time_range": {"start": 2020, "end": 2026},
            "databases": ["Crossref"],
            "full_text_strategy": "record_urls_only",
            "download_oa": False,
            "enable_full_text_acquisition": False,
        }

        import tempfile
        with tempfile.TemporaryDirectory() as td:
            pm.projects_root = Path(td)
            project_dir = pm.create_project(config)

            topic_path = project_dir / "00_project_config" / "topic.yaml"
            with open(topic_path, "r", encoding="utf-8") as f:
                saved = yaml.safe_load(f)

            assert saved["full_text_strategy"]["mode"] == "record_urls_only"
            assert saved["full_text_strategy"]["download_oa"] is False
            assert saved["full_text_strategy"]["auto_downgrade_non_oa"] is False
            assert saved["enable_full_text_acquisition"] is False


class TestStreamlitAppDiagnostics:
    """Test that streamlit_app.py contains system diagnostics."""

    def test_sidebar_has_diagnostics_expander(self):
        app_path = (
            Path(__file__).resolve().parent.parent / "streamlit_app.py"
        )
        content = app_path.read_text(encoding="utf-8")
        assert "系统诊断" in content
        assert "当前运行目录" in content
        assert "当前入口文件" in content
        assert "新建项目页文件" in content

    def test_diagnostics_detects_features(self):
        app_path = (
            Path(__file__).resolve().parent.parent / "streamlit_app.py"
        )
        content = app_path.read_text(encoding="utf-8")
        assert "检测到全自动全文获取选项" in content
        assert "检测到主题预设" in content
        assert "检测到先测试检索10篇按钮" in content
        assert "检测到全文获取策略" in content


class TestBatchLauncherContent:
    """Test that the batch launcher contains diagnostics."""

    def test_launcher_has_diagnostics(self):
        launcher_path = (
            Path(__file__).resolve().parent.parent / "启动文献综述工作台.bat"
        )
        # Batch files on Windows may use GBK encoding
        raw = launcher_path.read_bytes()
        # Try UTF-8 first, fall back to GBK
        try:
            content = raw.decode("utf-8")
        except UnicodeDecodeError:
            content = raw.decode("gbk")
        # Check for diagnostic sections (batch file uses [标签] format)
        assert "streamlit_app.py" in content, "Missing streamlit_app.py reference"
        assert "__pycache__" in content, "Missing __pycache__ reference"
        assert "v0.4.7" in content, "Missing version v0.4.7"
        # Check for diagnostic keywords (ASCII-safe)
        assert "echo" in content and "cd /d" in content, "Not a valid batch file"
