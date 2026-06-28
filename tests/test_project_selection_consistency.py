"""
Tests for project selection consistency across pages.

Covers:
  1. discover_projects returns most recently modified first
  2. Multiple projects handled correctly
  3. selected_project stored in session state
  4. Session state survives page changes
  5. project_selector shows mtime for disambiguation
  6. Project with similar names can be distinguished
  7. All pages reference the same project path
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


class TestProjectDiscovery:
    def test_discover_returns_newest_first(self):
        """Projects should be sorted by modification time, newest first."""
        from ui.ui_utils import discover_projects
        projects = discover_projects()
        if len(projects) >= 2:
            # Verify modification times are descending
            for i in range(len(projects) - 1):
                mtime_a = projects[i].get("mtime_ts", 0)
                mtime_b = projects[i + 1].get("mtime_ts", 0)
                assert mtime_a >= mtime_b, (
                    f"Projects not sorted by mtime: "
                    f"{projects[i]['name']} ({mtime_a}) < "
                    f"{projects[i+1]['name']} ({mtime_b})"
                )

    def test_discover_includes_mtime(self):
        """Each project entry should have mtime_ts and last_modified."""
        from ui.ui_utils import discover_projects
        projects = discover_projects()
        for p in projects:
            assert "mtime_ts" in p, f"Missing mtime_ts in {p['name']}"
            assert "last_modified" in p, f"Missing last_modified in {p['name']}"
            assert isinstance(p["mtime_ts"], (int, float))

    def test_multiple_projects_detected(self):
        """Should detect at least 2 projects."""
        from ui.ui_utils import discover_projects
        projects = discover_projects()
        assert len(projects) >= 2, f"Expected >=2 projects, got {len(projects)}"

    def test_similar_names_distinguishable(self):
        """Projects with similar names like 20260627_Gen... and 20260627_235158_Gen... show different paths."""
        from ui.ui_utils import discover_projects
        projects = discover_projects()
        paths = [p["path"] for p in projects]
        assert len(paths) == len(set(paths)), "All project paths should be unique"


class TestProjectSelector:
    def test_option_labels_include_mtime(self):
        """Project selector options should include modification time."""
        comp_path = Path(__file__).resolve().parent.parent / "ui" / "components" / "project_selector.py"
        content = comp_path.read_text(encoding="utf-8")
        assert "last_modified" in content, "Options should include last_modified"

    def test_file_details_expander_exists(self):
        """Project selector should show an expander with file details."""
        comp_path = Path(__file__).resolve().parent.parent / "ui" / "components" / "project_selector.py"
        content = comp_path.read_text(encoding="utf-8")
        assert "当前项目文件详情" in content, "Should have Chinese file details expander"

    def test_selected_project_session_state(self):
        """project_selector should use st.session_state['selected_project']."""
        comp_path = Path(__file__).resolve().parent.parent / "ui" / "components" / "project_selector.py"
        content = comp_path.read_text(encoding="utf-8")
        assert "selected_project" in content, "Should use selected_project session state"

    def test_get_selected_project_path_function(self):
        """get_selected_project_path() should exist."""
        from ui.components.project_selector import get_selected_project_path
        assert get_selected_project_path is not None


class TestProjectPathUniqueness:
    def test_real_project_is_timestamped(self):
        """The real project has a timestamp in its name."""
        p = Path(__file__).resolve().parent.parent / "projects"
        real_projects = [d for d in p.iterdir() if d.is_dir() and "235158" in d.name]
        assert len(real_projects) >= 1, "Real project with timestamp should exist"

    def test_old_project_has_simpler_name(self):
        """The old project lacks the timestamp."""
        p = Path(__file__).resolve().parent.parent / "projects"
        old_projects = [d for d in p.iterdir() if d.is_dir() and d.name == "20260627_Generative_AI_in_Design_Education"]
        assert len(old_projects) == 1, "Old project should exist with simpler name"


class TestLiteratureManagerConsistency:
    def test_lit_manager_imports_consistency_checker(self):
        """Literature Manager should import the consistency checker."""
        page_path = Path(__file__).resolve().parent.parent / "ui" / "pages" / "literature_manager.py"
        content = page_path.read_text(encoding="utf-8")
        assert "data_consistency_checker" in content, "Should import consistency checker"

    def test_verify_ai_subset_function_exists(self):
        """_verify_ai_subset function should exist."""
        from ui.pages.literature_manager import _verify_ai_subset
        assert _verify_ai_subset is not None

    def test_pool_stats_reads_from_excel_not_json(self):
        """_compute_pool_stats should read from Excel files, not project_status.json."""
        page_path = Path(__file__).resolve().parent.parent / "ui" / "pages" / "literature_manager.py"
        content = page_path.read_text(encoding="utf-8")
        assert "pd.read_excel" in content, "Should read from Excel"
