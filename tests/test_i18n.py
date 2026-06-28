"""
Tests for ui/i18n.py — Chinese/English localization mappings.

Covers:
  1. Page name mappings exist for all 9 pages
  2. Stage display names exist for all 15 stages
  3. Status labels exist for all common statuses
  4. Button labels exist for all major buttons
  5. Form labels exist
  6. Column mappings exist
  7. Readiness status messages exist
  8. Getting started steps exist (10 steps)
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ui.i18n import (
    PAGE_CN, STAGE_CN, STAGE_CN_SHORT, STATUS_CN, BUTTON_CN,
    FORM_CN, COLUMN_CN, READINESS_CN, GETTING_STARTED_STEPS,
    REVIEW_TYPE_CN, LANGUAGE_CN, DATABASE_CN, ABBREVIATIONS_CN,
)


class TestPageNames:
    def test_all_9_pages_have_chinese_names(self):
        expected = [
            "Dashboard", "New Review Project", "Search Pipeline",
            "Literature Manager", "PDF / OA Manager", "AI Reading Workspace",
            "Analysis Viewer", "Writing Workspace", "Settings",
        ]
        for page in expected:
            assert page in PAGE_CN, f"Missing Chinese name for page: {page}"
            assert PAGE_CN[page], f"Empty Chinese name for page: {page}"

    def test_page_count_is_9(self):
        assert len(PAGE_CN) == 9


class TestStageNames:
    def test_all_15_stages_have_chinese_names(self):
        expected_keys = [
            "01_project_created", "02_search_queries", "03_metadata_fetch",
            "04_deduplication", "05_oa_check", "06_verification",
            "07_relevance_scoring", "08_classification", "09_prisma",
            "10_visualization", "11_outputs", "12_quality_audit",
            "13_candidate_pools", "14_ai_reading_prompts", "15_ai_outputs_imported",
        ]
        for key in expected_keys:
            assert key in STAGE_CN, f"Missing Chinese name for stage: {key}"
            assert STAGE_CN[key], f"Empty Chinese name for stage: {key}"

    def test_short_labels_also_15(self):
        assert len(STAGE_CN_SHORT) == 15

    def test_stage_cn_count_is_15(self):
        assert len(STAGE_CN) == 15


class TestStatusLabels:
    def test_common_statuses_have_chinese(self):
        required = [
            "not_started", "running", "completed", "failed",
            "needs_manual_action", "pending", "warning", "in_progress",
        ]
        for s in required:
            assert s in STATUS_CN, f"Missing Chinese label for status: {s}"

    def test_readiness_messages_exist(self):
        required = [
            "READY FOR MANUAL AI READING",
            "READY_FOR_MANUAL_AI_READING_UI",
            "READY_FOR_V0.5_WRITING",
            "NOT_READY",
        ]
        for r in required:
            assert r in READINESS_CN, f"Missing readiness message: {r}"


class TestButtonLabels:
    def test_major_buttons_have_chinese(self):
        required = [
            "Create Project Only", "Generate Search Strategy",
            "Run Full Real Pipeline", "Open Project Folder",
            "Save Draft", "Export Markdown",
            "Validate AI Outputs", "Import AI Outputs",
            "Generate AI Reading Prompts", "Run Validation",
            "Save Settings",
        ]
        for b in required:
            assert b in BUTTON_CN, f"Missing Chinese label for button: {b}"


class TestFormLabels:
    def test_form_labels_exist(self):
        required = [
            "Research Topic / Keywords", "Review Type", "Language",
            "Start Year", "End Year", "Max Results Per Database",
        ]
        for f in required:
            assert f in FORM_CN, f"Missing Chinese label for form field: {f}"

    def test_review_types_have_chinese(self):
        assert len(REVIEW_TYPE_CN) == 4

    def test_languages_have_chinese(self):
        assert len(LANGUAGE_CN) == 3

    def test_databases_have_chinese(self):
        assert len(DATABASE_CN) >= 4


class TestColumnMappings:
    def test_key_columns_have_chinese(self):
        required = ["title", "authors", "year", "journal", "doi"]
        for c in required:
            assert c in COLUMN_CN, f"Missing Chinese label for column: {c}"


class TestGettingStarted:
    def test_10_steps_exist(self):
        assert len(GETTING_STARTED_STEPS) == 10

    def test_first_step_is_create_project(self):
        assert "新建综述项目" in GETTING_STARTED_STEPS[0]


class TestAbbreviations:
    def test_key_terms_have_explanations(self):
        required = ["SSCI", "AHCI", "Scopus", "DOI", "PRISMA", "OpenAlex", "API"]
        for a in required:
            assert a in ABBREVIATIONS_CN, f"Missing abbreviation: {a}"
