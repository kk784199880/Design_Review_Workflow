"""Tests for AI output validator (v0.4.0)."""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.ai_output_validator import AIOutputValidator


def make_source_record(title="Test Paper", doi="10.1234/test.1",
                       authors="Smith, J.", year=2024, journal="Design Studies"):
    return {
        "title": title, "authors": authors, "year": year,
        "journal": journal, "doi": doi, "abstract": "Test abstract.",
        "keywords": "design, AI", "source_database": "OpenAlex",
    }


def make_card(title="Test Paper", doi="10.1234/test.1",
              authors="Smith, J.", year=2024, lid=None):
    if lid is None:
        lid = f"LIT_{doi.split('/')[-1].replace('.', '_')}"
    return {
        "literature_id": "LIT_test_1",
        "title": title,
        "authors": authors,
        "year": year,
        "journal": "Design Studies",
        "doi": doi,
        "research_object": "Design students",
        "research_problem": "How GAI affects creativity",
        "theory_framework": "Constructivism",
        "method": "Mixed Methods",
        "main_findings": ["Finding A", "Finding B"],
        "design_education_contribution": "Test contribution",
        "needs_manual_check": False,
        "ai_confidence": "high",
        "confidence": "high",
        "ai_reading_mode": "full_text",
    }


def test_valid_card_passes():
    """A correct card passes validation."""
    validator = AIOutputValidator()
    src = make_source_record()
    card = make_card()

    result = validator.validate_card(card, src, 1)

    assert result["status"] == "PASS"
    assert result["hallucination_risk"] == "LOW"
    print("✓ test_valid_card_passes passed")


def test_missing_title_fails():
    """Card with empty title fails."""
    validator = AIOutputValidator()
    src = make_source_record()
    card = make_card(title="")

    result = validator.validate_card(card, src, 1)

    assert result["status"] == "FAIL"
    assert any("title" in str(i).lower() for i in result["issues"])
    print("✓ test_missing_title_fails passed")


def test_title_mismatch_warns():
    """Card with different title from source warns."""
    validator = AIOutputValidator()
    src = make_source_record(title="Original Title About Design")
    card = make_card(title="Completely Different Title")

    result = validator.validate_card(card, src, 1)

    assert result["status"] in ("WARN", "FAIL")
    assert any("title" in str(w).lower() for w in result["warnings"])
    print("✓ test_title_mismatch_warns passed")


def test_hallucinated_doi_detected():
    """DOI not in source record is detected as potential hallucination."""
    validator = AIOutputValidator()
    src = make_source_record(doi="")  # No DOI in source
    card = make_card(doi="10.1234/fake.doi")  # DOI in card

    result = validator.validate_card(card, src, 1)

    assert any("HALLUCINATION" in w.upper() for w in result["warnings"])
    print("✓ test_hallucinated_doi_detected passed")


def test_doi_mismatch_warns():
    """Card DOI different from source DOI triggers warning."""
    validator = AIOutputValidator()
    src = make_source_record(doi="10.1234/correct.1")
    card = make_card(doi="10.1234/wrong.1")

    result = validator.validate_card(card, src, 1)

    assert any("doi" in str(w).lower() for w in result["warnings"])
    print("✓ test_doi_mismatch_warns passed")


def test_author_mismatch_warns():
    """Different authors between card and source triggers warning."""
    validator = AIOutputValidator()
    src = make_source_record(authors="Smith, J., Jones, K.")
    card = make_card(authors="Wang, L., Zhang, M.")

    result = validator.validate_card(card, src, 1)

    assert any("author" in str(w).lower() for w in result["warnings"])
    print("✓ test_author_mismatch_warns passed")


def test_year_mismatch_warns():
    """Year mismatch triggers warning."""
    validator = AIOutputValidator()
    src = make_source_record(year=2024)
    card = make_card(year=2023)

    result = validator.validate_card(card, src, 1)

    assert any("year" in str(w).lower() for w in result["warnings"])
    print("✓ test_year_mismatch_warns passed")


def test_missing_required_fields_detected():
    """Missing required fields are flagged as issues."""
    validator = AIOutputValidator()
    src = make_source_record()
    card = make_card()
    card["research_object"] = ""
    card["main_findings"] = []

    result = validator.validate_card(card, src, 1)

    assert result["status"] in ("FAIL", "WARN")
    print("✓ test_missing_required_fields_detected passed")


def test_low_confidence_warns():
    """Low AI confidence triggers warning."""
    validator = AIOutputValidator()
    src = make_source_record()
    card = make_card()
    card["confidence"] = "low"

    result = validator.validate_card(card, src, 1)

    assert any("confidence" in str(w).lower() for w in result["warnings"])
    print("✓ test_low_confidence_warns passed")


def test_needs_manual_check_warns():
    """needs_manual_check=True triggers warning."""
    validator = AIOutputValidator()
    src = make_source_record()
    card = make_card()
    card["needs_manual_check"] = True

    result = validator.validate_card(card, src, 1)

    assert any("manual" in str(w).lower() for w in result["warnings"])
    print("✓ test_needs_manual_check_warns passed")


def test_validate_all():
    """validate_all processes all cards and tracks stats."""
    validator = AIOutputValidator()
    sources = [make_source_record(f"Paper {i}", f"10.1234/t.{i}") for i in range(5)]
    cards = [make_card(f"Paper {i}", f"10.1234/t.{i}") for i in range(5)]

    results = validator.validate_all(cards, sources)

    assert len(results) == 5
    assert validator.stats["total_validated"] == 5
    # Cards may pass or warn depending on field matching — but should not fail
    assert validator.stats["failed"] == 0
    print("✓ test_validate_all passed")


def test_extra_card_without_source_fails():
    """Card without matching source record fails."""
    validator = AIOutputValidator()
    sources = [make_source_record()]
    cards = [make_card(), make_card(title="Extra Paper")]

    results = validator.validate_all(cards, sources)

    assert len(results) == 2
    assert results[1]["status"] == "FAIL"
    assert "No matching source record" in str(results[1]["issues"])
    print("✓ test_extra_card_without_source_fails passed")


def test_save_report():
    """Save report generates both XLSX and MD files."""
    validator = AIOutputValidator()
    src = make_source_record()
    card = make_card()
    result = validator.validate_card(card, src, 1)

    with tempfile.TemporaryDirectory() as tmpdir:
        xlsx_path, md_path = validator.save_report(Path(tmpdir))

        assert xlsx_path.exists()
        assert md_path.exists()
        content = md_path.read_text(encoding="utf-8")
        assert "Validation Report" in content
        # Should have stats section
        assert "Total validated" in content
    print("✓ test_save_report passed")


def test_empty_input():
    """Empty input doesn't crash."""
    validator = AIOutputValidator()
    results = validator.validate_all([], [])
    assert len(results) == 0
    assert validator.stats["total_validated"] == 0
    print("✓ test_empty_input passed")


def test_titles_similar():
    """Similar titles pass the similarity check."""
    validator = AIOutputValidator()
    # Identical
    assert validator._titles_similar("Design Education", "Design Education") is True
    # Close match with period
    assert validator._titles_similar("Design Education.", "Design Education") is True
    # Long titles with same start
    t1 = "A systematic review of generative AI in design education curriculum and pedagogy"
    t2 = "A systematic review of generative AI in design education"
    assert validator._titles_similar(t1, t2) is True
    # Completely different
    assert validator._titles_similar("Design Education", "Quantum Physics") is False
    print("✓ test_titles_similar passed")


if __name__ == "__main__":
    print("Running AI output validator tests (v0.4.0)...\n")
    test_valid_card_passes()
    test_missing_title_fails()
    test_title_mismatch_warns()
    test_hallucinated_doi_detected()
    test_doi_mismatch_warns()
    test_author_mismatch_warns()
    test_year_mismatch_warns()
    test_missing_required_fields_detected()
    test_low_confidence_warns()
    test_needs_manual_check_warns()
    test_validate_all()
    test_extra_card_without_source_fails()
    test_save_report()
    test_empty_input()
    test_titles_similar()
    print("\nAll AI output validator tests passed! (15 tests)")
