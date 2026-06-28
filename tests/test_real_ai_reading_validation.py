"""
Tests for v0.4.1 real AI reading validation.

Covers:
  1. 10 batch outputs complete -> pass
  2. missing batch output -> fail
  3. invalid JSON -> fail
  4. unknown literature_id -> fail
  5. duplicated literature_id -> fail
  6. hallucinated DOI -> warning or fail
  7. hallucinated author -> warning or fail
  8. total cards not equal expected -> fail
  9. low confidence cards counted correctly
  10. needs_manual_check counted correctly
"""

import json
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd

from scripts.validate_real_ai_reading import (
    RealAIReadingValidator,
    EXPECTED_BATCH_COUNT,
    EXPECTED_CARDS_PER_BATCH,
    EXPECTED_TOTAL_CARDS,
)


# ------------------------------------------------------------------
# Fixtures
# ------------------------------------------------------------------

@pytest.fixture
def mock_project_dir(tmp_path):
    """Create a complete mock project with ai_reading_pool and ai_outputs."""
    project = tmp_path / "test_project"

    # Create directories
    pool_dir = project / "07_candidate_pools"
    pool_dir.mkdir(parents=True)

    outputs_dir = project / "10_ai_reading" / "ai_outputs"
    outputs_dir.mkdir(parents=True)

    # Create ai_reading_pool with 50 records
    records = []
    for i in range(50):
        records.append({
            "title": f"Test Paper {i:03d}",
            "authors": f"Author {i}, Coauthor {i}",
            "year": 2020 + (i % 7),
            "journal": "Journal of Design Studies",
            "doi": f"10.1000/test.{i:04d}",
            "source_database": "OpenAlex",
            "citation_count": 100 - i,
            "keywords": "design, AI, education",
            "abstract": f"Abstract for paper {i} with detailed content about design education and generative AI.",
            "Review_Theme": "Pedagogy and Curriculum",
            "Research_Method": "Mixed Methods",
            "Theory_Framework": "Constructivism",
            "data_mode": "REAL",
            "dedup_level": 0,
            "ai_reading_priority": "priority_1_core",
            "ai_reading_quality_score": 85,
            "open_access_status": "open",
            "pdf_url": f"https://example.com/pdf/{i}.pdf",
            "Classification_Confidence": "MEDIUM",
        })
    pd.DataFrame(records).to_excel(pool_dir / "ai_reading_pool.xlsx", index=False)

    return project


def make_valid_card(lid, title, authors, year, doi):
    """Create a valid v0.4.1 AI output card."""
    return {
        "literature_id": lid,
        "title": title,
        "authors": authors,
        "year": str(year),
        "journal_or_venue": "Journal of Design Studies",
        "doi": doi,
        "ai_reading_mode": "abstract_only",
        "research_object": "Design education practice",
        "research_problem": "AI integration in design pedagogy",
        "design_field": "Design Education",
        "theory_framework": "Constructivism",
        "key_concepts": ["generative AI", "design pedagogy"],
        "research_method": "Mixed Methods",
        "sample_data": "30 participants from design programs",
        "analysis_procedure": "Thematic analysis",
        "main_findings": [
            {"finding": "AI tools enhance design ideation", "evidence_basis": "abstract", "confidence": "medium"},
        ],
        "limitations": [
            {"limitation": "Small sample size", "evidence_basis": "author_stated", "confidence": "high"},
        ],
        "design_research_contribution": [
            {"contribution": "Framework for AI in design education", "contribution_type": "design_education", "confidence": "medium"},
        ],
        "review_theme": "Pedagogy and Curriculum",
        "section_support": ["Thematic Synthesis"],
        "possible_claims": [
            {"claim": "AI supports creative ideation", "can_support_section": "Thematic Synthesis", "confidence": "medium"},
        ],
        "manual_check_items": [],
        "confidence": "medium",
        "needs_manual_check": False,
    }


def write_batch_output(outputs_dir, batch_num, cards):
    """Write a valid batch output file."""
    output = {
        "batch_id": f"batch_{batch_num:03d}",
        "source_project": "test_project",
        "reading_mode": "abstract_only",
        "literature_cards": cards,
    }
    path = outputs_dir / f"batch_{batch_num:03d}_output.json"
    path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")


# ------------------------------------------------------------------
# Test 1: 10 batch outputs complete -> pass
# ------------------------------------------------------------------

def test_all_10_batches_complete_passes(mock_project_dir):
    """All 10 batch outputs with valid cards should pass."""
    for b in range(1, 11):
        cards = []
        for i in range(5):
            idx = (b - 1) * 5 + i
            cards.append(make_valid_card(
                f"LIT_test_{idx:04d}",
                f"Test Paper {idx:03d}",
                f"Author {idx}, Coauthor {idx}",
                2020 + (idx % 7),
                f"10.1000/test.{idx:04d}",
            ))
        write_batch_output(mock_project_dir / "10_ai_reading" / "ai_outputs", b, cards)

    validator = RealAIReadingValidator(mock_project_dir)
    results = validator.run()

    assert results["readiness"] == "READY_FOR_V0.5_WRITING"
    assert results["stats"].get("batch_outputs_found", 0) == 10
    assert results["stats"].get("total_cards_imported", 0) == 50


# ------------------------------------------------------------------
# Test 2: missing batch output -> fail
# ------------------------------------------------------------------

def test_missing_batch_output_fails(mock_project_dir):
    """Only 9 of 10 batches -> should NOT be ready."""
    for b in range(1, 10):  # Only 9 batches
        cards = []
        for i in range(5):
            idx = (b - 1) * 5 + i
            cards.append(make_valid_card(
                f"LIT_test_{idx:04d}",
                f"Test Paper {idx:03d}",
                f"Author {idx}",
                2020 + (idx % 7),
                f"10.1000/test.{idx:04d}",
            ))
        write_batch_output(mock_project_dir / "10_ai_reading" / "ai_outputs", b, cards)

    validator = RealAIReadingValidator(mock_project_dir)
    results = validator.run()

    assert results["readiness"] != "READY_FOR_V0.5_WRITING"
    assert results["stats"].get("batch_outputs_found", 0) == 9


# ------------------------------------------------------------------
# Test 3: invalid JSON -> fail
# ------------------------------------------------------------------

def test_invalid_json_fails(mock_project_dir):
    """An unparseable JSON file should cause validation failure."""
    outputs_dir = mock_project_dir / "10_ai_reading" / "ai_outputs"
    # Write valid batches for 1-9
    for b in range(1, 10):
        cards = [make_valid_card(f"LIT_test_{b}_{i}", f"Paper {b}_{i}", f"Author {b}", 2020, f"10.1000/test.{b}.{i}") for i in range(5)]
        write_batch_output(outputs_dir, b, cards)
    # Write invalid JSON for batch 10
    (outputs_dir / "batch_010_output.json").write_text("this is not json {{{", encoding="utf-8")

    validator = RealAIReadingValidator(mock_project_dir)
    results = validator.run()
    assert results["readiness"] != "READY_FOR_V0.5_WRITING"


# ------------------------------------------------------------------
# Test 4: unknown literature_id -> fail
# ------------------------------------------------------------------

def test_unknown_literature_id_fails(mock_project_dir):
    """Cards with literature_id not in source -> detected."""
    # Valid batch 1
    cards = [make_valid_card(f"LIT_test_{i:04d}", f"Test Paper {i:03d}", f"Author {i}", 2020, f"10.1000/test.{i:04d}") for i in range(5)]
    write_batch_output(mock_project_dir / "10_ai_reading" / "ai_outputs", 1, cards)
    # Batch 2 with unknown IDs
    unknown_cards = [make_valid_card(f"LIT_UNKNOWN_{i}", f"Unknown Paper {i}", "Ghost Author", 2025, "") for i in range(5)]
    write_batch_output(mock_project_dir / "10_ai_reading" / "ai_outputs", 2, unknown_cards)
    # Fill remaining batches
    for b in range(3, 11):
        batch_cards = [make_valid_card(f"LIT_extra_{b}_{i}", f"Extra Paper {b}_{i}", f"Author {b}", 2020, f"10.1000/extra.{b}.{i}") for i in range(5)]
        write_batch_output(mock_project_dir / "10_ai_reading" / "ai_outputs", b, batch_cards)

    validator = RealAIReadingValidator(mock_project_dir)
    results = validator.run()

    assert results["stats"].get("unknown_literature_ids", 0) > 0
    assert results["readiness"] != "READY_FOR_V0.5_WRITING"


# ------------------------------------------------------------------
# Test 5: duplicated literature_id -> fail
# ------------------------------------------------------------------

def test_duplicated_literature_id_fails(mock_project_dir):
    """Duplicate literature_ids across batches -> detected."""
    for b in range(1, 11):
        cards = [make_valid_card("LIT_DUPE_0001", f"Same Paper", "Same Author", 2020, "10.1000/dupe.0001") for _ in range(5)]
        write_batch_output(mock_project_dir / "10_ai_reading" / "ai_outputs", b, cards)

    validator = RealAIReadingValidator(mock_project_dir)
    results = validator.run()

    assert results["stats"].get("duplicated_literature_ids", 0) > 0
    assert results["readiness"] != "READY_FOR_V0.5_WRITING"


# ------------------------------------------------------------------
# Test 6: hallucinated DOI -> warning
# ------------------------------------------------------------------

def test_hallucinated_doi_warns(mock_project_dir):
    """A DOI not in source records -> warning."""
    outputs_dir = mock_project_dir / "10_ai_reading" / "ai_outputs"
    # Batch 1: valid
    cards1 = [make_valid_card(f"LIT_test_{i:04d}", f"Test Paper {i:03d}", f"Author {i}", 2020, f"10.1000/test.{i:04d}") for i in range(5)]
    write_batch_output(outputs_dir, 1, cards1)
    # Batch 2: card with hallucinated DOI
    cards2 = [make_valid_card(f"LIT_test_{i+5:04d}", f"Test Paper {i+5:03d}", f"Author {i+5}", 2020, f"10.1000/test.{i+5:04d}") for i in range(4)]
    cards2.append(make_valid_card("LIT_FAKE_001", "Fake Paper", "Fake Author", 2020, "10.9999/HALLUCINATED_DOI"))
    write_batch_output(outputs_dir, 2, cards2)
    # Fill rest
    for b in range(3, 11):
        cards = [make_valid_card(f"LIT_ok_{b}_{i}", f"OK Paper {b}_{i}", f"Author {b}", 2020, f"10.1000/ok.{b}.{i}") for i in range(5)]
        write_batch_output(outputs_dir, b, cards)

    validator = RealAIReadingValidator(mock_project_dir)
    results = validator.run()

    assert results["stats"].get("hallucinated_doi", 0) > 0


# ------------------------------------------------------------------
# Test 7: hallucinated author -> warning
# ------------------------------------------------------------------

def test_hallucinated_author_warns(mock_project_dir):
    """Author string that doesn't overlap with source -> warning."""
    outputs_dir = mock_project_dir / "10_ai_reading" / "ai_outputs"
    # Batch 1: card with wrong author but valid DOI
    cards1 = [make_valid_card(f"LIT_test_{i:04d}", f"Test Paper {i:03d}", f"Author {i}", 2020, f"10.1000/test.{i:04d}") for i in range(3)]
    cards1.append(make_valid_card("LIT_test_0003", "Test Paper 003", "COMPLETELY WRONG AUTHOR NAME", 2020, "10.1000/test.0003"))
    cards1.append(make_valid_card("LIT_test_0004", "Test Paper 004", "Author 4", 2020, "10.1000/test.0004"))
    write_batch_output(outputs_dir, 1, cards1)
    # Fill remaining
    for b in range(2, 11):
        cards = [make_valid_card(f"LIT_ok_{b}_{i}", f"OK Paper {b}_{i}", f"Author {b}", 2020, f"10.1000/ok.{b}.{i}") for i in range(5)]
        write_batch_output(outputs_dir, b, cards)

    validator = RealAIReadingValidator(mock_project_dir)
    results = validator.run()

    assert results["stats"].get("hallucinated_author", 0) > 0


# ------------------------------------------------------------------
# Test 8: total cards not equal expected -> fail
# ------------------------------------------------------------------

def test_wrong_card_count_fails(mock_project_dir):
    """If a batch has fewer cards than expected -> fail."""
    outputs_dir = mock_project_dir / "10_ai_reading" / "ai_outputs"
    # Batch 1: only 3 cards (should be 5)
    cards = [make_valid_card(f"LIT_test_{i:04d}", f"Test Paper {i:03d}", f"Author {i}", 2020, f"10.1000/test.{i:04d}") for i in range(3)]
    write_batch_output(outputs_dir, 1, cards)
    # Fill remaining
    for b in range(2, 11):
        cards = [make_valid_card(f"LIT_ok_{b}_{i}", f"OK Paper {b}_{i}", f"Author {b}", 2020, f"10.1000/ok.{b}.{i}") for i in range(5)]
        write_batch_output(outputs_dir, b, cards)

    validator = RealAIReadingValidator(mock_project_dir)
    results = validator.run()

    assert results["stats"].get("total_cards_imported", 0) != EXPECTED_TOTAL_CARDS


# ------------------------------------------------------------------
# Test 9: low confidence cards counted correctly
# ------------------------------------------------------------------

def test_low_confidence_cards_counted(mock_project_dir):
    """Low confidence cards should be counted correctly."""
    outputs_dir = mock_project_dir / "10_ai_reading" / "ai_outputs"
    # Batch 1: 2 low, 3 medium
    cards = []
    for i in range(5):
        card = make_valid_card(f"LIT_test_{i:04d}", f"Test Paper {i:03d}", f"Author {i}", 2020, f"10.1000/test.{i:04d}")
        if i < 2:
            card["confidence"] = "low"
            card["needs_manual_check"] = True
        cards.append(card)
    write_batch_output(outputs_dir, 1, cards)
    # Fill remaining with medium
    for b in range(2, 11):
        cards = [make_valid_card(f"LIT_ok_{b}_{i}", f"OK Paper {b}_{i}", f"Author {b}", 2020, f"10.1000/ok.{b}.{i}") for i in range(5)]
        write_batch_output(outputs_dir, b, cards)

    validator = RealAIReadingValidator(mock_project_dir)
    results = validator.run()

    assert results["stats"].get("low_confidence_cards", 0) == 2


# ------------------------------------------------------------------
# Test 10: needs_manual_check counted correctly
# ------------------------------------------------------------------

def test_needs_manual_check_counted(mock_project_dir):
    """Cards flagged needs_manual_check should be counted."""
    outputs_dir = mock_project_dir / "10_ai_reading" / "ai_outputs"
    # Batch 1: 3 need manual check
    cards = []
    for i in range(5):
        card = make_valid_card(f"LIT_test_{i:04d}", f"Test Paper {i:03d}", f"Author {i}", 2020, f"10.1000/test.{i:04d}")
        if i < 3:
            card["needs_manual_check"] = True
            card["manual_check_items"] = ["Needs full-text verification"]
        cards.append(card)
    write_batch_output(outputs_dir, 1, cards)
    for b in range(2, 11):
        cards = [make_valid_card(f"LIT_ok_{b}_{i}", f"OK Paper {b}_{i}", f"Author {b}", 2020, f"10.1000/ok.{b}.{i}") for i in range(5)]
        write_batch_output(outputs_dir, b, cards)

    validator = RealAIReadingValidator(mock_project_dir)
    results = validator.run()

    assert results["stats"].get("cards_needing_manual_check", 0) == 3


# ------------------------------------------------------------------
# Test 11: ai_outputs directory missing
# ------------------------------------------------------------------

def test_missing_outputs_directory(mock_project_dir):
    """No ai_outputs dir at all -> early failure."""
    import shutil
    shutil.rmtree(mock_project_dir / "10_ai_reading" / "ai_outputs")

    validator = RealAIReadingValidator(mock_project_dir)
    results = validator.run()

    assert results["readiness"] == "NOT_READY_FOR_V0.5_WRITING"


# ------------------------------------------------------------------
# Test 12: year mismatch detection
# ------------------------------------------------------------------

def test_year_mismatch_warns(mock_project_dir):
    """Year field not matching source -> warning."""
    outputs_dir = mock_project_dir / "10_ai_reading" / "ai_outputs"
    # Card with wrong year
    cards = [make_valid_card(f"LIT_test_{i:04d}", f"Test Paper {i:03d}", f"Author {i}", 1999, f"10.1000/test.{i:04d}") for i in range(5)]
    write_batch_output(outputs_dir, 1, cards)
    for b in range(2, 11):
        cards = [make_valid_card(f"LIT_ok_{b}_{i}", f"OK Paper {b}_{i}", f"Author {b}", 2020, f"10.1000/ok.{b}.{i}") for i in range(5)]
        write_batch_output(outputs_dir, b, cards)

    validator = RealAIReadingValidator(mock_project_dir)
    results = validator.run()

    # Year mismatches detected (source has 2020-2026, card says 1999)
    assert results["stats"].get("hallucinated_year", 0) > 0
