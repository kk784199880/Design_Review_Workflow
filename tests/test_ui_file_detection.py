"""
Tests for UI file detection — verifying that presence of specific files
correctly advances the auto-detected pipeline stage.

Covers 10 scenarios:
  1. Empty project -> 01_project_created
  2. Only topic.yaml -> 01_project_created
  3. Has search log -> 02_search_queries
  4. Has raw metadata -> 03_metadata_fetch
  5. Has dedup report -> 04_deduplication
  6. Has OA report -> 05_oa_check
  7. Has verification report -> 06_verification
  8. Has relevance report -> 07_relevance_scoring
  9. Has classification matrix -> 08_classification
  10. Has PRISMA SVG -> 09_prisma
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ui.ui_utils import detect_project_stage


def _make_project(base: Path, **files) -> Path:
    """Create a project directory with specified files."""
    project = base / "test_detect"
    project.mkdir()
    for rel_path, content in files.items():
        full = project / rel_path
        full.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, str):
            full.write_text(content, encoding="utf-8")
        else:
            full.write_bytes(content)
    return project


def test_empty_project(tmp_path):
    """Empty project dir — stage should be earliest."""
    p = tmp_path / "empty"
    p.mkdir()
    result = detect_project_stage(p)
    assert result["current_stage"] == "01_project_created"


def test_only_topic_yaml(tmp_path):
    """Only topic.yaml exists."""
    p = _make_project(tmp_path, **{
        "00_project_config/topic.yaml": "topic: Test\n",
    })
    result = detect_project_stage(p)
    assert result["stages"]["01_project_created"]["status"] == "complete"
    assert result["stages"]["02_search_queries"]["status"] == "pending"


def test_has_search_log(tmp_path):
    """Search log exists."""
    p = _make_project(tmp_path, **{
        "00_project_config/topic.yaml": "topic: Test\n",
        "01_search_logs/real_search_log.xlsx": b"",
    })
    result = detect_project_stage(p)
    assert result["stages"]["01_project_created"]["status"] == "complete"
    assert result["stages"]["02_search_queries"]["status"] == "complete"


def test_has_raw_metadata(tmp_path):
    """Raw metadata JSON exists."""
    p = _make_project(tmp_path, **{
        "00_project_config/topic.yaml": "topic: Test\n",
        "01_search_logs/real_search_log.xlsx": b"",
        "02_metadata_raw/openalex_raw.json": "{}",
    })
    result = detect_project_stage(p)
    assert result["stages"]["01_project_created"]["status"] == "complete"
    assert result["stages"]["02_search_queries"]["status"] == "complete"
    assert result["stages"]["03_metadata_fetch"]["status"] == "complete"


def test_has_dedup_report(tmp_path):
    """Deduplication report exists."""
    p = _make_project(tmp_path, **{
        "00_project_config/topic.yaml": "topic: Test\n",
        "01_search_logs/real_search_log.xlsx": b"",
        "02_metadata_raw/openalex_raw.json": "{}",
        "03_metadata_cleaned/real_duplicate_report.md": "# Report",
    })
    result = detect_project_stage(p)
    assert result["stages"]["04_deduplication"]["status"] == "complete"


def test_has_oa_report(tmp_path):
    """OA report exists."""
    p = _make_project(tmp_path, **{
        "00_project_config/topic.yaml": "topic: Test\n",
        "01_search_logs/real_search_log.xlsx": b"",
        "02_metadata_raw/openalex_raw.json": "{}",
        "03_metadata_cleaned/real_duplicate_report.md": "# Report",
        "04_pdfs/oa_status_report.md": "# OA Report",
    })
    result = detect_project_stage(p)
    assert result["stages"]["05_oa_check"]["status"] == "complete"


def test_has_verification_report(tmp_path):
    """Verification report exists."""
    p = _make_project(tmp_path, **{
        "00_project_config/topic.yaml": "topic: Test\n",
        "01_search_logs/real_search_log.xlsx": b"",
        "02_metadata_raw/openalex_raw.json": "{}",
        "03_metadata_cleaned/real_duplicate_report.md": "# Report",
        "04_pdfs/oa_status_report.md": "# OA Report",
        "03_metadata_cleaned/verification_report.md": "# V",
    })
    result = detect_project_stage(p)
    assert result["stages"]["06_verification"]["status"] == "complete"


def test_has_relevance_report(tmp_path):
    """Relevance report exists."""
    p = _make_project(tmp_path, **{
        "00_project_config/topic.yaml": "topic: Test\n",
        "01_search_logs/real_search_log.xlsx": b"",
        "02_metadata_raw/openalex_raw.json": "{}",
        "03_metadata_cleaned/real_duplicate_report.md": "# Report",
        "04_pdfs/oa_status_report.md": "# OA Report",
        "03_metadata_cleaned/verification_report.md": "# V",
        "03_metadata_cleaned/relevance_report.md": "# R",
    })
    result = detect_project_stage(p)
    assert result["stages"]["07_relevance_scoring"]["status"] == "complete"


def test_has_classification_matrix(tmp_path):
    """Classification matrix exists."""
    p = _make_project(tmp_path, **{
        "00_project_config/topic.yaml": "topic: Test\n",
        "01_search_logs/real_search_log.xlsx": b"",
        "02_metadata_raw/openalex_raw.json": "{}",
        "03_metadata_cleaned/real_duplicate_report.md": "# Report",
        "04_pdfs/oa_status_report.md": "# OA Report",
        "03_metadata_cleaned/verification_report.md": "# V",
        "03_metadata_cleaned/relevance_report.md": "# R",
        "06_analysis/real_classification_matrix.xlsx": b"",
    })
    result = detect_project_stage(p)
    assert result["stages"]["08_classification"]["status"] == "complete"


def test_has_prisma_svg(tmp_path):
    """PRISMA SVG exists."""
    p = _make_project(tmp_path, **{
        "00_project_config/topic.yaml": "topic: Test\n",
        "01_search_logs/real_search_log.xlsx": b"",
        "02_metadata_raw/openalex_raw.json": "{}",
        "03_metadata_cleaned/real_duplicate_report.md": "# Report",
        "04_pdfs/oa_status_report.md": "# OA Report",
        "03_metadata_cleaned/verification_report.md": "# V",
        "03_metadata_cleaned/relevance_report.md": "# R",
        "06_analysis/real_classification_matrix.xlsx": b"",
        "06_analysis/real_prisma_flow.svg": "<svg></svg>",
    })
    result = detect_project_stage(p)
    assert result["stages"]["09_prisma"]["status"] == "complete"
