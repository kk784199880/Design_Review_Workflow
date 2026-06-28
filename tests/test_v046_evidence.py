"""
Tests for v0.4.6 evidence panel helpers in dashboard.py.

Covers:
  1. _check_sample_data — detects sample vs real data
  2. _get_pool_sizes — reads candidate pool sizes
  3. _get_ai_status — detects prompts and outputs
  4. _count_api_sources — counts by source database
  5. _derive_next_step — recommends correct next action
  6. _derive_workflow_step_status — maps stages to 5 workflow steps
"""

import json
import sys
import tempfile
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ui.pages.dashboard import (
    _check_sample_data,
    _get_pool_sizes,
    _get_ai_status,
    _count_api_sources,
    _derive_next_step,
    _derive_workflow_step_status,
    _get_ft_acquisition_stats,
)
from ui.i18n import WORKFLOW_STEPS_CN


def _make_temp_project(tmp_path, **kwargs):
    """Create a minimal project directory structure for testing."""
    project_dir = tmp_path / "test_project"
    project_dir.mkdir()

    # 07_candidate_pools
    pool_dir = project_dir / "07_candidate_pools"
    pool_dir.mkdir(parents=True)

    # 10_ai_reading
    ai_dir = project_dir / "10_ai_reading"
    ai_dir.mkdir(parents=True)
    (ai_dir / "prompt_batches").mkdir(exist_ok=True)
    (ai_dir / "ai_outputs").mkdir(exist_ok=True)

    # 02_metadata_raw
    raw_dir = project_dir / "02_metadata_raw"
    raw_dir.mkdir(parents=True)

    # 03_metadata_cleaned
    clean_dir = project_dir / "03_metadata_cleaned"
    clean_dir.mkdir(parents=True)

    return project_dir


class TestCheckSampleData:
    """Test _check_sample_data function."""

    def test_no_pools_returns_real(self, tmp_path):
        project_dir = tmp_path / "empty_project"
        project_dir.mkdir()
        (project_dir / "07_candidate_pools").mkdir()
        result = _check_sample_data(project_dir)
        assert result["is_real"] is True
        assert result["has_sample"] is False
        assert result["sample_count"] == 0

    def test_pool_with_sample_data_detected(self, tmp_path):
        project_dir = _make_temp_project(tmp_path)
        pool_dir = project_dir / "07_candidate_pools"

        df = pd.DataFrame({
            "title": ["Paper 1", "Paper 2", "Paper 3"],
            "is_sample": [True, False, False],
        })
        df.to_excel(pool_dir / "final_candidate_pool.xlsx", index=False)

        result = _check_sample_data(project_dir)
        assert result["is_real"] is False
        assert result["has_sample"] is True
        assert result["sample_count"] == 1

    def test_pool_with_source_database_sample(self, tmp_path):
        project_dir = _make_temp_project(tmp_path)
        pool_dir = project_dir / "07_candidate_pools"

        df = pd.DataFrame({
            "title": ["Paper 1", "Paper 2"],
            "source_database": ["sample", "openalex"],
        })
        df.to_excel(pool_dir / "ai_reading_pool.xlsx", index=False)

        result = _check_sample_data(project_dir)
        assert result["is_real"] is False
        assert result["sample_count"] == 1

    def test_all_real_data(self, tmp_path):
        project_dir = _make_temp_project(tmp_path)
        pool_dir = project_dir / "07_candidate_pools"

        df = pd.DataFrame({
            "title": ["Paper 1", "Paper 2", "Paper 3"],
            "source_database": ["openalex", "crossref", "semantic_scholar"],
            "is_sample": [False, False, False],
        })
        df.to_excel(pool_dir / "final_candidate_pool.xlsx", index=False)

        result = _check_sample_data(project_dir)
        assert result["is_real"] is True
        assert result["has_sample"] is False
        assert result["sample_count"] == 0


class TestGetPoolSizes:
    """Test _get_pool_sizes function."""

    def test_empty_dir_returns_zeros(self, tmp_path):
        project_dir = _make_temp_project(tmp_path)
        sizes = _get_pool_sizes(project_dir)
        assert sizes["final_candidate_pool"] == 0
        assert sizes["ai_reading_pool"] == 0
        assert sizes["manual_review_pool"] == 0
        assert sizes["excluded_pool"] == 0

    def test_reads_actual_pool_sizes(self, tmp_path):
        project_dir = _make_temp_project(tmp_path)
        pool_dir = project_dir / "07_candidate_pools"

        pd.DataFrame({"title": [f"P{i}" for i in range(15)]}).to_excel(
            pool_dir / "final_candidate_pool.xlsx", index=False)
        pd.DataFrame({"title": [f"P{i}" for i in range(8)]}).to_excel(
            pool_dir / "ai_reading_pool.xlsx", index=False)
        pd.DataFrame({"title": [f"P{i}" for i in range(3)]}).to_excel(
            pool_dir / "manual_review_pool.xlsx", index=False)

        sizes = _get_pool_sizes(project_dir)
        assert sizes["final_candidate_pool"] == 15
        assert sizes["ai_reading_pool"] == 8
        assert sizes["manual_review_pool"] == 3
        assert sizes["excluded_pool"] == 0


class TestGetAiStatus:
    """Test _get_ai_status function."""

    def test_no_files_returns_empty(self, tmp_path):
        project_dir = _make_temp_project(tmp_path)
        status = _get_ai_status(project_dir)
        assert status["has_prompts"] is False
        assert status["has_outputs"] is False
        assert status["prompt_count"] == 0
        assert status["output_count"] == 0

    def test_detects_prompts(self, tmp_path):
        project_dir = _make_temp_project(tmp_path)
        prompt_dir = project_dir / "10_ai_reading" / "prompt_batches"
        for i in range(1, 4):
            (prompt_dir / f"batch_{i:03d}_prompt.md").write_text(f"# Batch {i}")
        status = _get_ai_status(project_dir)
        assert status["has_prompts"] is True
        assert status["prompt_count"] == 3
        assert status["has_outputs"] is False

    def test_detects_outputs(self, tmp_path):
        project_dir = _make_temp_project(tmp_path)
        output_dir = project_dir / "10_ai_reading" / "ai_outputs"
        for i in range(1, 3):
            (output_dir / f"batch_{i:03d}_output.json").write_text(
                json.dumps({"literature_cards": [{"title": f"P{i}"}]})
            )
        status = _get_ai_status(project_dir)
        assert status["has_outputs"] is True
        assert status["output_count"] == 2

    def test_both_prompts_and_outputs(self, tmp_path):
        project_dir = _make_temp_project(tmp_path)
        (project_dir / "10_ai_reading" / "prompt_batches" / "batch_001_prompt.md").write_text("# Test")
        (project_dir / "10_ai_reading" / "ai_outputs" / "batch_001_output.json").write_text("{}")
        status = _get_ai_status(project_dir)
        assert status["has_prompts"] is True
        assert status["has_outputs"] is True


class TestCountApiSources:
    """Test _count_api_sources function."""

    def test_no_raw_files_returns_empty(self, tmp_path):
        project_dir = _make_temp_project(tmp_path)
        sources = _count_api_sources(project_dir)
        assert sources == {}

    def test_counts_sources_from_json_list(self, tmp_path):
        project_dir = _make_temp_project(tmp_path)
        raw_dir = project_dir / "02_metadata_raw"
        data = [
            {"source_database": "openalex", "title": "A"},
            {"source_database": "crossref", "title": "B"},
            {"source_database": "openalex", "title": "C"},
        ]
        (raw_dir / "results.json").write_text(json.dumps(data))
        sources = _count_api_sources(project_dir)
        assert sources.get("openalex") == 2
        assert sources.get("crossref") == 1

    def test_counts_from_single_dict(self, tmp_path):
        project_dir = _make_temp_project(tmp_path)
        raw_dir = project_dir / "02_metadata_raw"
        (raw_dir / "single.json").write_text(json.dumps({"source_database": "semantic_scholar"}))
        sources = _count_api_sources(project_dir)
        assert sources.get("semantic_scholar") == 1


class TestDeriveNextStep:
    """Test _derive_next_step function."""

    def make_step_results(self, statuses):
        """Build step_results list from a dict of step_number -> status."""
        results = []
        for step in WORKFLOW_STEPS_CN:
            s = statuses.get(step["number"], "pending")
            results.append({**step, "status": s})
        return results

    def test_all_complete_with_outputs_returns_ready_for_writing(self, tmp_path):
        project_dir = _make_temp_project(tmp_path)
        # Add AI outputs
        (project_dir / "10_ai_reading" / "ai_outputs" / "batch_001_output.json").write_text(
            json.dumps({"literature_cards": [{"title": "Test"}]})
        )
        step_results = self.make_step_results({
            "Step 1": "complete", "Step 2": "complete",
            "Step 3": "complete", "Step 4": "complete",
            "Step 5": "complete",
        })
        assert _derive_next_step(step_results, project_dir) == "ready_for_writing"

    def test_step_1_pending_returns_not_started(self, tmp_path):
        project_dir = _make_temp_project(tmp_path)
        step_results = self.make_step_results({"Step 1": "pending"})
        assert _derive_next_step(step_results, project_dir) == "not_started"

    def test_step_3_pending_returns_need_full_text(self, tmp_path):
        project_dir = _make_temp_project(tmp_path)
        step_results = self.make_step_results({
            "Step 1": "complete", "Step 2": "complete",
            "Step 3": "pending",
        })
        assert _derive_next_step(step_results, project_dir) == "need_full_text"

    def test_step_4_pending_returns_need_ai_reading(self, tmp_path):
        project_dir = _make_temp_project(tmp_path)
        step_results = self.make_step_results({
            "Step 1": "complete", "Step 2": "complete",
            "Step 3": "complete", "Step 4": "pending",
        })
        assert _derive_next_step(step_results, project_dir) == "need_ai_reading"

    def test_has_prompts_no_outputs_returns_need_ai_reading(self, tmp_path):
        project_dir = _make_temp_project(tmp_path)
        (project_dir / "10_ai_reading" / "prompt_batches" / "batch_001_prompt.md").write_text("# Test")
        step_results = self.make_step_results({
            "Step 1": "complete", "Step 2": "complete",
            "Step 3": "complete", "Step 4": "complete",
        })
        assert _derive_next_step(step_results, project_dir) == "need_ai_reading"

    def test_none_project_dir_returns_not_started(self):
        step_results = self.make_step_results({})
        assert _derive_next_step(step_results, None) == "not_started"


class TestDeriveWorkflowStepStatus:
    """Test _derive_workflow_step_status function."""

    def test_all_pending_stages(self, tmp_path):
        project_dir = _make_temp_project(tmp_path)
        stages = {
            "current_stage": "01_project_created",
            "stages": {},
            "_project_dir": project_dir,
        }
        results = _derive_workflow_step_status(stages)
        assert len(results) == 5
        for step in results:
            assert step["status"] == "pending"

    def test_step_1_complete(self, tmp_path):
        project_dir = _make_temp_project(tmp_path)
        stages = {
            "current_stage": "02_search_queries",
            "stages": {
                "01_project_created": {"status": "complete", "timestamp": None},
                "02_search_queries": {"status": "complete", "timestamp": None},
            },
            "_project_dir": project_dir,
        }
        results = _derive_workflow_step_status(stages)
        assert results[0]["status"] == "complete"  # Step 1
        assert results[1]["status"] == "pending"    # Step 2

    def test_step_2_in_progress(self, tmp_path):
        project_dir = _make_temp_project(tmp_path)
        stages = {
            "current_stage": "03_metadata_fetch",
            "stages": {
                "01_project_created": {"status": "complete", "timestamp": None},
                "02_search_queries": {"status": "complete", "timestamp": None},
                "03_metadata_fetch": {"status": "complete", "timestamp": None},
            },
            "_project_dir": project_dir,
        }
        results = _derive_workflow_step_status(stages)
        assert results[0]["status"] == "complete"    # Step 1 all complete
        assert results[1]["status"] == "in_progress"  # Step 2 partial

    def test_full_text_acquisition_complete_detected(self, tmp_path):
        project_dir = _make_temp_project(tmp_path)
        (project_dir / "10_ai_reading" / "full_text_acquisition_results.xlsx").write_text("")

        stages = {
            "current_stage": "14_ai_reading_prompts",
            "stages": {
                "01_project_created": {"status": "complete", "timestamp": None},
                "02_search_queries": {"status": "complete", "timestamp": None},
                "03_metadata_fetch": {"status": "complete", "timestamp": None},
                "04_deduplication": {"status": "complete", "timestamp": None},
                "05_oa_check": {"status": "complete", "timestamp": None},
                "06_verification": {"status": "complete", "timestamp": None},
                "07_relevance_scoring": {"status": "complete", "timestamp": None},
                "08_classification": {"status": "complete", "timestamp": None},
                "09_prisma": {"status": "complete", "timestamp": None},
                "10_visualization": {"status": "complete", "timestamp": None},
                "11_outputs": {"status": "complete", "timestamp": None},
                "12_quality_audit": {"status": "complete", "timestamp": None},
                "13_candidate_pools": {"status": "complete", "timestamp": None},
                "14_ai_reading_prompts": {"status": "complete", "timestamp": None},
            },
            "_project_dir": project_dir,
        }
        results = _derive_workflow_step_status(stages)
        assert results[0]["status"] == "complete"  # Step 1
        assert results[1]["status"] == "complete"  # Step 2
        # Step 3: only stage_key is "full_text_acquisition" — file exists → complete
        assert results[2]["status"] == "complete"


class TestGetFtAcquisitionStats:
    """Test _get_ft_acquisition_stats function."""

    def test_no_file_returns_none(self, tmp_path):
        project_dir = _make_temp_project(tmp_path)
        assert _get_ft_acquisition_stats(project_dir) is None

    def test_reads_acquisition_stats(self, tmp_path):
        project_dir = _make_temp_project(tmp_path)
        df = pd.DataFrame({
            "title": ["P1", "P2", "P3", "P4"],
            "full_text_acquisition_status": [
                "full_text_url_available", "abstract_only",
                "full_text_url_available", "metadata_only",
            ],
            "ai_reading_level": ["full_text", "abstract_only", "full_text", "metadata_only"],
        })
        df.to_excel(
            project_dir / "10_ai_reading" / "full_text_acquisition_results.xlsx",
            index=False,
        )
        stats = _get_ft_acquisition_stats(project_dir)
        assert stats is not None
        assert stats["total"] == 4
        assert stats["full_text_url_available"] == 2
        assert stats["abstract_only"] == 1
        assert stats["metadata_only"] == 1
