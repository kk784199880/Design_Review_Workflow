"""
Tests for v0.4.6 UI infrastructure: i18n labels, topic presets, workflow steps, display mode.

Covers:
  1. TOPIC_PRESETS_CN structure and required presets
  2. WORKFLOW_STEPS_CN — exactly 5 steps with required keys
  3. FULL_TEXT_STRATEGY_CN — all 4 strategies present
  4. DISPLAY_MODE_CN — user/developer mode labels complete
  5. NEXT_STEP_SUGGESTIONS_CN — all 7 suggestion labels present
  6. EVIDENCE_LABELS_CN — all expected labels present
  7. Session state default: display_mode = "user"
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


class TestTopicPresets:
    """Test TOPIC_PRESETS_CN structure and content."""

    def test_two_presets_exist(self):
        from ui.i18n import TOPIC_PRESETS_CN
        assert len(TOPIC_PRESETS_CN) == 2
        assert "Generative AI in Design Education" in TOPIC_PRESETS_CN
        assert "Sustainable Industrial Design" in TOPIC_PRESETS_CN

    def test_preset_has_required_fields(self):
        from ui.i18n import TOPIC_PRESETS_CN
        for key, preset in TOPIC_PRESETS_CN.items():
            assert "label" in preset, f"{key} missing label"
            assert "keywords" in preset, f"{key} missing keywords"
            assert "description" in preset, f"{key} missing description"
            assert isinstance(preset["label"], str) and len(preset["label"]) > 0
            assert isinstance(preset["keywords"], str) and len(preset["keywords"]) > 0

    def test_sustainable_preset_has_exclusions(self):
        from ui.i18n import TOPIC_PRESETS_CN
        sd = TOPIC_PRESETS_CN["Sustainable Industrial Design"]
        assert "exclude_keywords" in sd
        assert len(sd["exclude_keywords"]) > 0
        assert "architecture" in sd["exclude_keywords"].lower()

    def test_generative_ai_preset_no_exclusions(self):
        from ui.i18n import TOPIC_PRESETS_CN
        ga = TOPIC_PRESETS_CN["Generative AI in Design Education"]
        assert ga.get("exclude_keywords", "") == ""


class TestWorkflowSteps:
    """Test WORKFLOW_STEPS_CN structure."""

    def test_exactly_five_steps(self):
        from ui.i18n import WORKFLOW_STEPS_CN
        assert len(WORKFLOW_STEPS_CN) == 5

    def test_each_step_has_required_fields(self):
        from ui.i18n import WORKFLOW_STEPS_CN
        for step in WORKFLOW_STEPS_CN:
            assert "number" in step
            assert "title" in step
            assert "description" in step
            assert "stage_keys" in step
            assert isinstance(step["stage_keys"], list)
            assert len(step["stage_keys"]) > 0

    def test_step_numbers_are_sequential(self):
        from ui.i18n import WORKFLOW_STEPS_CN
        expected = ["Step 1", "Step 2", "Step 3", "Step 4", "Step 5"]
        actual = [s["number"] for s in WORKFLOW_STEPS_CN]
        assert actual == expected

    def test_step_3_is_full_text_acquisition(self):
        from ui.i18n import WORKFLOW_STEPS_CN
        step3 = WORKFLOW_STEPS_CN[2]
        assert step3["number"] == "Step 3"
        assert "全文获取" in step3["title"]

    def test_step_4_is_ai_reading(self):
        from ui.i18n import WORKFLOW_STEPS_CN
        step4 = WORKFLOW_STEPS_CN[3]
        assert step4["number"] == "Step 4"
        assert "AI精读" in step4["title"]

    def test_step_1_stages_are_project_setup(self):
        from ui.i18n import WORKFLOW_STEPS_CN
        step1 = WORKFLOW_STEPS_CN[0]
        assert "01_project_created" in step1["stage_keys"]
        assert "02_search_queries" in step1["stage_keys"]


class TestFullTextStrategy:
    """Test FULL_TEXT_STRATEGY_CN options."""

    def test_four_strategies(self):
        from ui.i18n import FULL_TEXT_STRATEGY_CN
        assert len(FULL_TEXT_STRATEGY_CN) == 4
        assert "record_urls_only" in FULL_TEXT_STRATEGY_CN
        assert "download_oa_pdfs" in FULL_TEXT_STRATEGY_CN
        assert "full_cascade" in FULL_TEXT_STRATEGY_CN
        assert "auto_downgrade" in FULL_TEXT_STRATEGY_CN

    def test_each_strategy_has_description(self):
        from ui.i18n import FULL_TEXT_STRATEGY_CN
        for key, desc in FULL_TEXT_STRATEGY_CN.items():
            assert isinstance(desc, str) and len(desc) > 0


class TestDisplayMode:
    """Test DISPLAY_MODE_CN labels."""

    def test_required_keys_present(self):
        from ui.i18n import DISPLAY_MODE_CN
        for key in ["title", "user_mode", "developer_mode", "user_mode_desc", "developer_mode_desc"]:
            assert key in DISPLAY_MODE_CN, f"Missing {key}"

    def test_mode_labels_are_different(self):
        from ui.i18n import DISPLAY_MODE_CN
        assert DISPLAY_MODE_CN["user_mode"] != DISPLAY_MODE_CN["developer_mode"]


class TestNextStepSuggestions:
    """Test NEXT_STEP_SUGGESTIONS_CN labels."""

    def test_all_suggestion_labels_present(self):
        from ui.i18n import NEXT_STEP_SUGGESTIONS_CN
        expected = [
            "title", "not_started", "need_full_text", "need_ai_reading",
            "ai_not_imported", "ready_for_writing", "ready_for_analysis",
        ]
        for key in expected:
            assert key in NEXT_STEP_SUGGESTIONS_CN, f"Missing {key}"

    def test_labels_are_non_empty_strings(self):
        from ui.i18n import NEXT_STEP_SUGGESTIONS_CN
        for key, val in NEXT_STEP_SUGGESTIONS_CN.items():
            assert isinstance(val, str) and len(val) > 0, f"Empty label: {key}"


class TestEvidenceLabels:
    """Test EVIDENCE_LABELS_CN labels."""

    def test_core_labels_present(self):
        from ui.i18n import EVIDENCE_LABELS_CN
        expected = [
            "title", "sample_data_warning", "real_data_confirmed",
            "api_source_counts", "raw_files", "doi_validation",
            "dedup_results", "year_validation", "literature_pools",
            "full_text_acquisition", "ai_status", "ai_not_completed",
            "abstract_warning", "why_fast", "why_fast_explanation",
        ]
        for key in expected:
            assert key in EVIDENCE_LABELS_CN, f"Missing {key}"

    def test_why_fast_is_multiline(self):
        from ui.i18n import EVIDENCE_LABELS_CN
        explanation = EVIDENCE_LABELS_CN["why_fast_explanation"]
        assert "\n" in explanation or len(explanation) > 100


class TestI18nNoHardcodedEnglish:
    """Ensure no hardcoded English labels in new i18n dicts."""

    def test_workflow_step_titles_are_chinese(self):
        from ui.i18n import WORKFLOW_STEPS_CN
        for step in WORKFLOW_STEPS_CN:
            # Title and description should contain Chinese characters
            assert any('一' <= c <= '鿿' for c in step["title"]), \
                f"Step {step['number']} title not Chinese: {step['title']}"
            assert any('一' <= c <= '鿿' for c in step["description"]), \
                f"Step {step['number']} description not Chinese"

    def test_display_mode_labels_are_chinese(self):
        from ui.i18n import DISPLAY_MODE_CN
        for key in ["title", "user_mode", "developer_mode"]:
            assert any('一' <= c <= '鿿' for c in DISPLAY_MODE_CN[key]), \
                f"DISPLAY_MODE_CN[{key}] not Chinese"
