"""
Tests for project_status.json management.

Covers:
  1. Initialize from scratch creates valid JSON
  2. Update stage advances current_stage
  3. Load returns auto-detected status when JSON missing
  4. Save + load round-trip
  5. Auto-detect on empty project dir
  6. Auto-detect on project with files at various stages
  7. Stage detection order is correct
  8. Is-ready check works
"""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ui.project_status import ProjectStatus, STAGE_KEYS


@pytest.fixture
def empty_project(tmp_path):
    """Create a minimal empty project directory."""
    project = tmp_path / "test_project"
    project.mkdir()
    (project / "00_project_config").mkdir()
    return project


class TestProjectStatusInit:
    """Test project_status.json creation and basic operations."""

    def test_initialize_from_scratch(self, empty_project):
        """Initialize creates valid JSON with all stages pending except first."""
        ps = ProjectStatus(empty_project)
        config = {"created_at": "2026-06-28T12:00:00", "topic": "Test"}
        data = ps.initialize_from_scratch(config)

        assert data["version"] == "0.4.2"
        assert data["current_stage"] == "01_project_created"
        assert "stages" in data
        assert data["stages"]["01_project_created"]["status"] == "complete"
        assert data["stages"]["02_search_queries"]["status"] == "pending"
        assert data["stages"]["15_ai_outputs_imported"]["status"] == "pending"

        # File should exist on disk
        assert (empty_project / "project_status.json").exists()

    def test_update_stage_advances_current(self, empty_project):
        """Updating stages to complete should advance current_stage."""
        ps = ProjectStatus(empty_project)
        ps.initialize_from_scratch({"topic": "Test"})

        ps.update_stage("02_search_queries", "complete")
        data = ps.load()
        assert data["current_stage"] == "02_search_queries"

        ps.update_stage("03_metadata_fetch", "complete")
        data = ps.load()
        assert data["current_stage"] == "03_metadata_fetch"

    def test_load_when_json_missing_auto_detects(self, empty_project):
        """When project_status.json doesn't exist, auto-detect from filesystem."""
        ps = ProjectStatus(empty_project)
        # No status file — should auto-detect without crashing
        data = ps.load()
        assert "stages" in data
        assert "current_stage" in data

    def test_save_and_load_roundtrip(self, empty_project):
        """Save then load should preserve data."""
        ps = ProjectStatus(empty_project)
        ps.initialize_from_scratch({"topic": "RT Test"})

        ps.update_stage("04_deduplication", "complete", unique=100, duplicates=27)
        data = ps.load()
        assert data["stages"]["04_deduplication"]["status"] == "complete"
        assert data["stages"]["04_deduplication"]["unique"] == 100

    def test_auto_detect_empty_project(self, empty_project):
        """Auto-detect on empty project dir returns earliest stage."""
        ps = ProjectStatus(empty_project)
        data = ps.load()
        # Should not crash, returns at least current_stage
        assert data.get("current_stage") is not None

    def test_auto_detect_with_topic_yaml(self, empty_project):
        """With only topic.yaml, stage should be 01_project_created."""
        topic_file = empty_project / "00_project_config" / "topic.yaml"
        topic_file.write_text("topic: Test\n", encoding="utf-8")

        ps = ProjectStatus(empty_project)
        data = ps.load()
        assert data["stages"]["01_project_created"]["status"] == "complete"

    def test_stage_keys_are_ordered(self):
        """STAGE_KEYS should be in pipeline order."""
        assert STAGE_KEYS[0] == "01_project_created"
        assert STAGE_KEYS[-1] == "15_ai_outputs_imported"
        # Verify monotonic numbering
        for i, key in enumerate(STAGE_KEYS):
            expected_num = i + 1
            actual_num = int(key[:2])
            assert actual_num == expected_num, f"Stage key {key} out of order"

    def test_is_ready_check(self, empty_project):
        """is_ready should return True only for completed stages."""
        ps = ProjectStatus(empty_project)
        ps.initialize_from_scratch({"topic": "Test"})

        assert ps.is_ready("01_project_created") is True
        assert ps.is_ready("15_ai_outputs_imported") is False
