"""Tests for project_manager module."""

import sys
import shutil
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.project_manager import ProjectManager


def test_create_project():
    """Test that a project is created with correct folder structure."""
    # Use temp directory
    temp_dir = Path(tempfile.mkdtemp())
    try:
        pm = ProjectManager(projects_root=temp_dir)

        config = {
            "topic": "Test Review Project",
            "language": "English",
            "review_type": "Scoping Review",
            "time_range": {"start": 2020, "end": 2024},
            "databases": ["OpenAlex", "Crossref"],
            "generate_cn_template": False,
            "generate_en_template": True,
            "ai_model": "local",
        }

        project_dir = pm.create_project(config)

        # Check project exists
        assert project_dir.exists(), "Project directory was not created"

        # Check all required folders
        expected_folders = [
            "00_project_config",
            "01_search_logs",
            "02_metadata_raw",
            "03_metadata_cleaned",
            "04_pdfs/open_access",
            "04_pdfs/manual_upload",
            "04_pdfs/unavailable",
            "05_reading_cards",
            "06_analysis",
            "07_writing",
            "08_exports",
        ]

        for folder in expected_folders:
            folder_path = project_dir / folder
            assert folder_path.exists(), f"Missing folder: {folder}"

        # Check required config files
        expected_files = [
            "00_project_config/topic.yaml",
            "00_project_config/search_strategy.md",
            "00_project_config/inclusion_exclusion_criteria.md",
        ]

        for file in expected_files:
            file_path = project_dir / file
            assert file_path.exists(), f"Missing file: {file}"

        # Check topic.yaml content
        topic_path = project_dir / "00_project_config" / "topic.yaml"
        with open(topic_path, "r", encoding="utf-8") as f:
            content = f.read()
            assert "Test Review Project" in content

        print("✓ test_create_project passed")

    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


def test_list_projects():
    """Test listing projects."""
    temp_dir = Path(tempfile.mkdtemp())
    try:
        pm = ProjectManager(projects_root=temp_dir)

        config = {
            "topic": "Test Project A",
            "language": "English",
            "review_type": "Scoping Review",
            "time_range": {"start": 2020, "end": 2024},
            "databases": ["OpenAlex"],
            "generate_cn_template": False,
            "generate_en_template": True,
            "ai_model": "local",
        }

        pm.create_project(config)
        projects = pm.list_projects()

        assert len(projects) == 1
        assert "Test_Project_A" in str(projects[0])

        print("✓ test_list_projects passed")

    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


def test_get_project_config():
    """Test loading project config."""
    temp_dir = Path(tempfile.mkdtemp())
    try:
        pm = ProjectManager(projects_root=temp_dir)

        config = {
            "topic": "Config Test",
            "language": "Bilingual",
            "review_type": "Narrative Review",
            "time_range": {"start": 2018, "end": 2025},
            "databases": ["Crossref"],
            "generate_cn_template": True,
            "generate_en_template": False,
            "ai_model": "claude",
        }

        project_dir = pm.create_project(config)
        loaded = pm.get_project_config(project_dir)

        assert loaded["topic"] == "Config Test"
        assert loaded["language"] == "Bilingual"
        assert loaded["review_type"] == "Narrative Review"

        print("✓ test_get_project_config passed")

    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == "__main__":
    print("Running project_manager tests...\n")
    test_create_project()
    test_list_projects()
    test_get_project_config()
    print("\nAll project_manager tests passed!")
