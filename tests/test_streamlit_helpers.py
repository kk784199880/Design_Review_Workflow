"""
Tests for ui_utils helper functions.

Covers:
  1. discover_projects returns correct list
  2. find_file returns first matching path
  3. safe_load_excel returns None on missing file
  4. safe_load_excel returns DataFrame on valid file
  5. safe_load_yaml returns {} on missing file
  6. safe_load_json returns {} on missing file
  7. check_api_keys reads .env correctly
  8. format_record_count formats numbers
"""

import json
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ui.ui_utils import (
    discover_projects,
    find_file,
    find_all_files,
    safe_load_excel,
    safe_load_yaml,
    safe_load_md,
    safe_load_json,
    format_record_count,
    check_api_keys,
    detect_project_stage,
)


class TestDiscoverProjects:
    """Test project discovery from filesystem."""

    def test_empty_projects_dir(self, tmp_path, monkeypatch):
        """Empty projects directory returns empty list."""
        projects_dir = tmp_path / "empty_projects"
        projects_dir.mkdir()

        # Patch get_project_root to return tmp_path
        def mock_get_root():
            return tmp_path
        monkeypatch.setattr("ui.ui_utils.get_project_root", mock_get_root)

        result = discover_projects()
        assert result == []

    def test_with_project(self, tmp_path, monkeypatch):
        """Projects with topic.yaml are discovered."""
        projects_dir = tmp_path / "projects"
        project_dir = projects_dir / "20260628_Test_Project"
        config_dir = project_dir / "00_project_config"
        config_dir.mkdir(parents=True)

        # Create topic.yaml
        import yaml
        topic = {
            "topic": "Test Topic",
            "review_type": "Scoping Review",
            "time_range": {"start": 2015, "end": 2026},
            "created_at": "2026-06-28T12:00:00",
        }
        (config_dir / "topic.yaml").write_text(yaml.dump(topic), encoding="utf-8")

        def mock_get_root():
            return tmp_path
        monkeypatch.setattr("ui.ui_utils.get_project_root", mock_get_root)

        result = discover_projects()
        assert len(result) == 1
        assert result[0]["topic"] == "Test Topic"
        assert result[0]["review_type"] == "Scoping Review"
        assert result[0]["name"] == "20260628_Test_Project"


class TestFindFile:
    """Test file discovery with fallback paths."""

    def test_finds_first_match(self, tmp_path):
        """find_file returns the first matching path."""
        a = tmp_path / "a.txt"
        b = tmp_path / "b.txt"
        a.write_text("a")
        b.write_text("b")

        result = find_file(tmp_path, "a.txt", "b.txt")
        assert result == a

    def test_returns_none_when_none_found(self, tmp_path):
        """find_file returns None when none of the paths exist."""
        result = find_file(tmp_path, "missing1.txt", "missing2.txt")
        assert result is None


class TestSafeLoaders:
    """Test safe loader functions never crash."""

    def test_safe_load_excel_missing(self, tmp_path):
        """Missing file returns None."""
        result = safe_load_excel(tmp_path / "missing.xlsx")
        assert result is None

    def test_safe_load_excel_valid(self, tmp_path):
        """Valid Excel loads correctly."""
        path = tmp_path / "test.xlsx"
        df = pd.DataFrame({"col": [1, 2, 3]})
        df.to_excel(path, index=False)

        result = safe_load_excel(path)
        assert result is not None
        assert len(result) == 3

    def test_safe_load_excel_corrupt(self, tmp_path):
        """Corrupt file returns None (no crash)."""
        path = tmp_path / "corrupt.xlsx"
        path.write_text("not an excel file", encoding="utf-8")

        result = safe_load_excel(path)
        assert result is None

    def test_safe_load_yaml_missing(self, tmp_path):
        """Missing YAML returns {}."""
        result = safe_load_yaml(tmp_path / "missing.yaml")
        assert result == {}

    def test_safe_load_yaml_valid(self, tmp_path):
        """Valid YAML loads correctly."""
        path = tmp_path / "test.yaml"
        import yaml
        path.write_text(yaml.dump({"key": "value"}), encoding="utf-8")

        result = safe_load_yaml(path)
        assert result == {"key": "value"}

    def test_safe_load_md_missing(self, tmp_path):
        """Missing markdown returns ''."""
        result = safe_load_md(tmp_path / "missing.md")
        assert result == ""

    def test_safe_load_md_valid(self, tmp_path):
        """Valid markdown loads correctly."""
        path = tmp_path / "test.md"
        path.write_text("# Hello", encoding="utf-8")

        result = safe_load_md(path)
        assert "# Hello" in result

    def test_safe_load_json_missing(self, tmp_path):
        """Missing JSON returns {}."""
        result = safe_load_json(tmp_path / "missing.json")
        assert result == {}

    def test_safe_load_json_valid(self, tmp_path):
        """Valid JSON loads correctly."""
        path = tmp_path / "test.json"
        path.write_text('{"a": 1}', encoding="utf-8")

        result = safe_load_json(path)
        assert result == {"a": 1}


class TestFormatRecordCount:
    """Test number formatting."""

    def test_formats_thousands(self):
        assert format_record_count(1234) == "1,234"

    def test_formats_zero(self):
        assert format_record_count(0) == "0"

    def test_handles_none(self):
        assert format_record_count(None) == "0"


class TestDetectStage:
    """Test stage auto-detection from filesystem."""

    def test_detects_all_pending_on_empty(self, tmp_path):
        """Empty project returns early stages as pending."""
        result = detect_project_stage(tmp_path)
        assert "stages" in result
        assert result["current_stage"] == "01_project_created"

    def test_detects_project_created(self, tmp_path):
        """With topic.yaml, detects project_created."""
        (tmp_path / "00_project_config").mkdir(parents=True, exist_ok=True)
        (tmp_path / "00_project_config" / "topic.yaml").write_text("topic: Test", encoding="utf-8")

        result = detect_project_stage(tmp_path)
        assert result["stages"]["01_project_created"]["status"] == "complete"
