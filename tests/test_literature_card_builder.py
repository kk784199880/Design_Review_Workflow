"""Tests for literature card builder (v0.4.0)."""

import sys
import json
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.literature_card_builder import LiteratureCardBuilder


def make_record(title="Test Paper", year=2024, abstract="Test abstract with enough content for analysis purposes.",
                doi="10.1234/test.1", authors="Smith, J.", journal="Design Studies",
                pdf_url="https://example.com/paper.pdf", open_access_status="open"):
    return {
        "title": title, "authors": authors, "year": year, "journal": journal,
        "abstract": abstract, "keywords": "design, AI", "doi": doi,
        "source_database": "OpenAlex", "citation_count": 10,
        "open_access_status": open_access_status, "pdf_url": pdf_url,
        "document_type": "Journal Article", "language": "en",
        "data_mode": "REAL", "retrieval_status": "OK",
        "Relevance_Level": "high", "Relevance_Score": 8,
        "Initial_Screening_Decision": "include_candidate",
        "Review_Theme": "Pedagogy and Curriculum",
        "Research_Method": "Mixed Methods",
        "Theory_Framework": "Constructivism",
        "Classification_Confidence": "HIGH",
        "ai_reading_priority": "priority_1_core",
        "ai_reading_quality_score": 10,
    }


def test_build_blank_card():
    """Blank card has correct metadata fields populated."""
    builder = LiteratureCardBuilder()
    rec = make_record()
    card = builder.build_blank_card(rec, 1)

    assert card["title"] == "Test Paper"
    assert card["literature_id"] != ""
    assert card["data_mode"] == "REAL"
    assert card["ai_reading_mode"] in ("full_text", "abstract_only", "metadata_only")
    assert card["research_object"] == ""  # AI must fill
    assert card["main_findings"] == []     # AI must fill
    assert card["abstract_used"] is True
    print("✓ test_build_blank_card passed")


def test_blank_card_metadata_only():
    """Card without abstract gets metadata_only mode."""
    builder = LiteratureCardBuilder()
    rec = make_record(abstract="")
    card = builder.build_blank_card(rec, 1)

    assert card["ai_reading_mode"] == "metadata_only"
    assert card["needs_manual_check"] is True
    print("✓ test_blank_card_metadata_only passed")


def test_blank_card_abstract_only():
    """Card with abstract but no PDF gets abstract_only mode."""
    builder = LiteratureCardBuilder()
    rec = make_record(pdf_url="", open_access_status="closed")
    card = builder.build_blank_card(rec, 1)

    assert card["ai_reading_mode"] == "abstract_only"
    print("✓ test_blank_card_abstract_only passed")


def test_build_blank_cards():
    """Build blank cards for multiple records."""
    builder = LiteratureCardBuilder()
    records = [make_record(f"Paper {i}", doi=f"10.1234/test.{i}") for i in range(5)]
    cards = builder.build_blank_cards(records)

    assert len(cards) == 5
    for i, card in enumerate(cards):
        assert card["title"] == f"Paper {i}"
        assert card["literature_id"] != ""
    print("✓ test_build_blank_cards passed")


def test_literature_id_from_doi():
    """Literature ID is derived from DOI."""
    builder = LiteratureCardBuilder()
    rec = make_record(doi="10.1234/test.paper.1")
    card = builder.build_blank_card(rec, 1)

    assert "test_paper_1" in card["literature_id"] or "LIT_" in card["literature_id"]
    print("✓ test_literature_id_from_doi passed")


def test_save_card_md():
    """Card MD file is saved correctly."""
    builder = LiteratureCardBuilder()
    rec = make_record()
    card = builder.build_blank_card(rec, 1)

    with tempfile.TemporaryDirectory() as tmpdir:
        path = builder.save_card_md(card, Path(tmpdir))
        assert path.exists()
        content = path.read_text(encoding="utf-8")
        assert "Literature Card" in content
        assert "Test Paper" in content
    print("✓ test_save_card_md passed")


def test_save_card_json():
    """Card JSON file is saved correctly and is valid JSON."""
    builder = LiteratureCardBuilder()
    rec = make_record()
    card = builder.build_blank_card(rec, 1)

    with tempfile.TemporaryDirectory() as tmpdir:
        path = builder.save_card_json(card, Path(tmpdir))
        assert path.exists()
        data = json.loads(path.read_text(encoding="utf-8"))
        assert data["title"] == "Test Paper"
        assert isinstance(data["main_findings"], list)
    print("✓ test_save_card_json passed")


def test_save_all_cards():
    """Save all cards creates both MD and JSON directories."""
    builder = LiteratureCardBuilder()
    records = [make_record(f"Paper {i}", doi=f"10.1234/t.{i}") for i in range(3)]
    cards = builder.build_blank_cards(records)

    with tempfile.TemporaryDirectory() as tmpdir:
        project_dir = Path(tmpdir)
        paths = builder.save_all_cards(cards, project_dir)

        assert len(paths["md"]) == 3
        assert len(paths["json"]) == 3
        for p in paths["md"]:
            assert p.exists()
        for p in paths["json"]:
            assert p.exists()
    print("✓ test_save_all_cards passed")


def test_build_batch_prompt():
    """Batch prompt contains all required sections."""
    builder = LiteratureCardBuilder()
    records = [make_record(f"Paper {i}", doi=f"10.1234/b.{i}") for i in range(3)]

    prompt = builder.build_batch_prompt(records, batch_id=1, start_index=1)

    assert "Batch 001" in prompt
    assert "Paper 1" in prompt
    assert "Paper 3" in prompt
    assert "OUTPUT JSON SCHEMA" in prompt
    assert "literature_cards" in prompt
    assert "CRITICAL RULES" in prompt
    print("✓ test_build_batch_prompt passed")


def test_batch_prompt_max_5():
    """Batch prompt handles exactly 5 records."""
    builder = LiteratureCardBuilder()
    records = [make_record(f"Paper {i}", doi=f"10.1234/m.{i}") for i in range(5)]

    prompt = builder.build_batch_prompt(records, batch_id=1, start_index=1)

    for i in range(1, 6):
        assert f"Paper {i}" in prompt
    print("✓ test_batch_prompt_max_5 passed")


def test_populate_card_from_ai():
    """Populating a blank card with AI output fills fields correctly."""
    builder = LiteratureCardBuilder()
    rec = make_record()
    blank = builder.build_blank_card(rec, 1)

    ai_output = {
        "research_object": "Design students",
        "research_problem": "How GAI affects creativity",
        "main_findings": ["Finding A", "Finding B"],
        "design_education_contribution": "Evidence for curriculum design",
        "confidence": "high",
        "needs_manual_check": False,
    }

    populated = builder.populate_card_from_ai(blank, ai_output)

    assert populated["research_object"] == "Design students"
    assert populated["main_findings"] == ["Finding A", "Finding B"]
    assert populated["ai_confidence"] == "high"
    assert populated["needs_manual_check"] is False
    # Original metadata preserved
    assert populated["title"] == "Test Paper"
    print("✓ test_populate_card_from_ai passed")


def test_empty_input():
    """Empty records list produces empty cards list."""
    builder = LiteratureCardBuilder()
    cards = builder.build_blank_cards([])
    assert len(cards) == 0
    print("✓ test_empty_input passed")


if __name__ == "__main__":
    print("Running literature card builder tests (v0.4.0)...\n")
    test_build_blank_card()
    test_blank_card_metadata_only()
    test_blank_card_abstract_only()
    test_build_blank_cards()
    test_literature_id_from_doi()
    test_save_card_md()
    test_save_card_json()
    test_save_all_cards()
    test_build_batch_prompt()
    test_batch_prompt_max_5()
    test_populate_card_from_ai()
    test_empty_input()
    print("\nAll literature card builder tests passed! (12 tests)")
