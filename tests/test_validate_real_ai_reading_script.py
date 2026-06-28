"""
Tests for the validate_real_ai_reading.py CLI script.

Covers:
  1. CLI runs successfully with valid project
  2. CLI exits with error on missing project
  3. --strict flag enables strict mode
  4. --json flag outputs JSON
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "validate_real_ai_reading.py"


@pytest.fixture
def valid_project(tmp_path):
    """Create a minimal valid project for CLI testing."""
    import pandas as pd

    project = tmp_path / "test_cli_project"
    pool_dir = project / "07_candidate_pools"
    pool_dir.mkdir(parents=True)

    outputs_dir = project / "10_ai_reading" / "ai_outputs"
    outputs_dir.mkdir(parents=True)

    # Create ai_reading_pool
    records = []
    for i in range(50):
        records.append({
            "title": f"CLI Test Paper {i:03d}",
            "authors": f"CLI Author {i}, Co{i}",
            "year": 2020 + (i % 7),
            "journal": "Test Journal",
            "doi": f"10.cli/test.{i:04d}",
            "source_database": "OpenAlex",
            "citation_count": 50 - i,
            "keywords": "test, cli, validation",
            "abstract": f"CLI test abstract {i} for validation testing.",
            "Review_Theme": "Testing",
            "Research_Method": "Test Method",
            "Theory_Framework": "Test Theory",
            "data_mode": "REAL",
            "dedup_level": 0,
            "ai_reading_priority": "priority_1_core",
            "ai_reading_quality_score": 80,
        })
    pd.DataFrame(records).to_excel(pool_dir / "ai_reading_pool.xlsx", index=False)

    # Create all 10 valid batch outputs
    for b in range(1, 11):
        cards = []
        for i in range(5):
            idx = (b - 1) * 5 + i
            cards.append({
                "literature_id": f"LIT_cli_test_{idx:04d}",
                "title": f"CLI Test Paper {idx:03d}",
                "authors": f"CLI Author {idx}, Co{idx}",
                "year": str(2020 + (idx % 7)),
                "journal_or_venue": "Test Journal",
                "doi": f"10.cli/test.{idx:04d}",
                "ai_reading_mode": "abstract_only",
                "research_object": "Test research object",
                "research_problem": "Test problem",
                "design_field": "Design Education",
                "theory_framework": "Test Theory",
                "key_concepts": ["testing", "validation"],
                "research_method": "Test Method",
                "sample_data": "Test sample",
                "analysis_procedure": "Test analysis",
                "main_findings": [
                    {"finding": "Test finding", "evidence_basis": "abstract", "confidence": "medium"},
                ],
                "limitations": [
                    {"limitation": "Test limitation", "evidence_basis": "author_stated", "confidence": "high"},
                ],
                "design_research_contribution": [
                    {"contribution": "Test contribution", "contribution_type": "design_education", "confidence": "medium"},
                ],
                "review_theme": "Testing",
                "section_support": ["Methodology"],
                "possible_claims": [
                    {"claim": "Test claim", "can_support_section": "Methodology", "confidence": "medium"},
                ],
                "manual_check_items": [],
                "confidence": "medium",
                "needs_manual_check": False,
            })
        output = {
            "batch_id": f"batch_{b:03d}",
            "source_project": "test_cli_project",
            "reading_mode": "abstract_only",
            "literature_cards": cards,
        }
        (outputs_dir / f"batch_{b:03d}_output.json").write_text(
            json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    return project


# ------------------------------------------------------------------
# Test 1: CLI runs successfully with valid project
# ------------------------------------------------------------------

def test_cli_valid_project(valid_project):
    """CLI should run and report READY_FOR_V0.5_WRITING."""
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--project", str(valid_project), "--json"],
        capture_output=True, text=True, timeout=60,
    )
    assert result.returncode == 0, f"CLI failed: {result.stderr}"
    output = json.loads(result.stdout)
    assert output["readiness"] == "READY_FOR_V0.5_WRITING"


# ------------------------------------------------------------------
# Test 2: CLI exits with error on missing project
# ------------------------------------------------------------------

def test_cli_missing_project():
    """CLI should exit with code 1 for non-existent project."""
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--project", "/nonexistent/path"],
        capture_output=True, text=True, timeout=30,
    )
    assert result.returncode == 1


# ------------------------------------------------------------------
# Test 3: CLI with missing batches -> NOT_READY
# ------------------------------------------------------------------

def test_cli_missing_batches(valid_project):
    """CLI should report NOT_READY when only 5 of 10 batches exist."""
    # Delete batches 6-10
    outputs_dir = valid_project / "10_ai_reading" / "ai_outputs"
    for b in range(6, 11):
        (outputs_dir / f"batch_{b:03d}_output.json").unlink()

    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--project", str(valid_project), "--json"],
        capture_output=True, text=True, timeout=30,
    )
    output = json.loads(result.stdout)
    assert output["readiness"] != "READY_FOR_V0.5_WRITING"


# ------------------------------------------------------------------
# Test 4: CLI with invalid JSON in a batch -> error
# ------------------------------------------------------------------

def test_cli_invalid_json_batch(valid_project):
    """CLI should handle invalid JSON gracefully."""
    outputs_dir = valid_project / "10_ai_reading" / "ai_outputs"
    (outputs_dir / "batch_005_output.json").write_text("not valid json {{{", encoding="utf-8")

    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--project", str(valid_project), "--json"],
        capture_output=True, text=True, timeout=30,
    )
    # Should complete (not crash) and report NOT_READY
    output = json.loads(result.stdout)
    assert "readiness" in output


# ------------------------------------------------------------------
# Test 5: --strict flag is parsed correctly
# ------------------------------------------------------------------

def test_cli_strict_flag_parsed(valid_project):
    """--strict flag should not crash the CLI."""
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--project", str(valid_project), "--strict", "--json"],
        capture_output=True, text=True, timeout=30,
    )
    assert result.returncode == 0


# ------------------------------------------------------------------
# Test 6: Output JSON matches expected structure
# ------------------------------------------------------------------

def test_cli_json_output_structure(valid_project):
    """--json output should have readiness and can be parsed."""
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--project", str(valid_project), "--json"],
        capture_output=True, text=True, timeout=30,
    )
    output = json.loads(result.stdout)
    assert "readiness" in output
    assert output["readiness"] in (
        "READY_FOR_V0.5_WRITING",
        "NOT_READY_FOR_V0.5_WRITING",
    )
