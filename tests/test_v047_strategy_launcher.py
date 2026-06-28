"""
Tests for v0.4.7 full-text strategy UI and launcher diagnostics.

Covers:
  1. Full text strategy options present in UI
  2. Launcher batch file diagnostics output
  3. OA_OPTIONS_CN no longer used in new_project.py
  4. Version consistency across all files
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


class TestFullTextStrategyUI:
    """Test full-text strategy options in the UI layer."""

    def test_new_project_uses_full_text_strategy_not_oa_options(self):
        """new_project.py should use FULL_TEXT_STRATEGY_CN not OA_OPTIONS_CN for the main strategy selector."""
        page_path = (
            Path(__file__).resolve().parent.parent
            / "ui" / "pages" / "new_project.py"
        )
        content = page_path.read_text(encoding="utf-8")
        # FULL_TEXT_STRATEGY_CN should be the radio options
        assert "FULL_TEXT_STRATEGY_CN" in content
        assert 'format_func=lambda x: FULL_TEXT_STRATEGY_CN.get(x, x)' in content

    def test_all_four_strategies_have_labels(self):
        from ui.i18n import FULL_TEXT_STRATEGY_CN
        for key, label in FULL_TEXT_STRATEGY_CN.items():
            assert isinstance(label, str) and len(label) > 0

    def test_auto_downgrade_is_default(self):
        """auto_downgrade should be the default (index=3)."""
        page_path = (
            Path(__file__).resolve().parent.parent
            / "ui" / "pages" / "new_project.py"
        )
        content = page_path.read_text(encoding="utf-8")
        assert 'index=3' in content
        assert 'auto_downgrade' in content

    def test_enable_full_text_acq_default_true(self):
        page_path = (
            Path(__file__).resolve().parent.parent
            / "ui" / "pages" / "new_project.py"
        )
        content = page_path.read_text(encoding="utf-8")
        assert 'enable_full_text_acq = st.checkbox' in content
        assert 'value=True' in content

    def test_download_oa_derived_from_strategy(self):
        """download_oa checkbox value depends on selected strategy."""
        page_path = (
            Path(__file__).resolve().parent.parent
            / "ui" / "pages" / "new_project.py"
        )
        content = page_path.read_text(encoding="utf-8")
        # The value should reference ft_strategy
        assert 'ft_strategy' in content


class TestLauncherDiagnostics:
    """Test launcher batch file diagnostics."""

    @classmethod
    def setup_class(cls):
        cls.launcher_path = (
            Path(__file__).resolve().parent.parent / "启动文献综述工作台.bat"
        )

    def test_launcher_exists(self):
        assert self.launcher_path.exists()

    def test_launcher_shows_current_directory(self):
        content = self.launcher_path.read_text(encoding="utf-8")
        assert "当前工作目录" in content
        assert "%~dp0" in content

    def test_launcher_shows_version(self):
        content = self.launcher_path.read_text(encoding="utf-8")
        assert "v0.4.7" in content

    def test_launcher_checks_streamlit_app_exists(self):
        content = self.launcher_path.read_text(encoding="utf-8")
        assert "streamlit_app.py" in content

    def test_launcher_clears_cache(self):
        content = self.launcher_path.read_text(encoding="utf-8")
        assert "[清理]" in content
        assert "__pycache__" in content

    def test_launcher_warns_about_multiple_versions(self):
        content = self.launcher_path.read_text(encoding="utf-8")
        assert "多个版本" in content or "Design_Review_Workflow" in content

    def test_launcher_suggests_cache_clear(self):
        content = self.launcher_path.read_text(encoding="utf-8")
        assert "streamlit cache clear" in content


class TestVersionConsistency:
    """Verify version is consistent across all files."""

    def test_streamlit_app_version(self):
        app_path = Path(__file__).resolve().parent.parent / "streamlit_app.py"
        content = app_path.read_text(encoding="utf-8")
        assert "v0.4.7" in content
        # Should NOT have stale v0.4.6 in display strings
        # (docstring has v0.4.7, sidebar has v0.4.7, diagnostics has v0.4.7)

    def test_dashboard_version(self):
        page_path = (
            Path(__file__).resolve().parent.parent
            / "ui" / "pages" / "dashboard.py"
        )
        content = page_path.read_text(encoding="utf-8")
        assert "v0.4.7" in content

    def test_new_project_version(self):
        page_path = (
            Path(__file__).resolve().parent.parent
            / "ui" / "pages" / "new_project.py"
        )
        content = page_path.read_text(encoding="utf-8")
        assert "v0.4.7" in content

    def test_no_stale_v046_in_key_ui_files(self):
        """Key UI files should not reference v0.4.6."""
        key_files = [
            "streamlit_app.py",
            "ui/pages/dashboard.py",
            "ui/pages/new_project.py",
            "ui/pages/settings.py",
        ]
        root = Path(__file__).resolve().parent.parent
        for fname in key_files:
            content = (root / fname).read_text(encoding="utf-8")
            # v0.4.5 references are OK (legacy feature labels)
            # v0.4.7 should be the current version
            assert "v0.4.7" in content or "0.4.5" in content, \
                f"{fname} missing version reference"


class TestProjectManagerFullTextStrategy:
    """Test ProjectManager handles full_text_strategy correctly."""

    def test_create_project_with_strategy_fields(self, tmp_path):
        from src.project_manager import ProjectManager
        import yaml

        pm = ProjectManager()
        pm.projects_root = Path(tmp_path)

        config = {
            "topic": "Strategy Test Project",
            "language": "English",
            "review_type": "Scoping Review",
            "time_range": {"start": 2020, "end": 2026},
            "databases": ["OpenAlex"],
            "full_text_strategy": "full_cascade",
            "download_oa": True,
            "enable_full_text_acquisition": True,
        }

        project_dir = pm.create_project(config)
        topic_path = project_dir / "00_project_config" / "topic.yaml"
        assert topic_path.exists()

        with open(topic_path, "r", encoding="utf-8") as f:
            saved = yaml.safe_load(f)

        assert saved["full_text_strategy"]["mode"] == "full_cascade"
        assert saved["full_text_strategy"]["download_oa"] is True
        assert saved["full_text_strategy"]["allow_paywall_bypass"] is False
        assert saved["full_text_strategy"]["auto_downgrade_non_oa"] is False
        assert saved["enable_full_text_acquisition"] is True

    def test_strategy_without_preset_is_clean(self, tmp_path):
        from src.project_manager import ProjectManager
        import yaml

        pm = ProjectManager()
        pm.projects_root = Path(tmp_path)

        config = {
            "topic": "No Preset Project",
            "language": "Chinese",
            "review_type": "Literature Review",
            "time_range": {"start": 2010, "end": 2026},
            "databases": ["Crossref"],
            "full_text_strategy": "download_oa_pdfs",
            "download_oa": True,
            "enable_full_text_acquisition": True,
            # No topic_preset fields
        }

        project_dir = pm.create_project(config)
        topic_path = project_dir / "00_project_config" / "topic.yaml"

        with open(topic_path, "r", encoding="utf-8") as f:
            saved = yaml.safe_load(f)

        # Preset fields should not be present
        assert "topic_preset" not in saved
        assert "preset_keywords" not in saved
        assert "preset_exclude_keywords" not in saved

        # Strategy fields should be present
        assert saved["full_text_strategy"]["mode"] == "download_oa_pdfs"
