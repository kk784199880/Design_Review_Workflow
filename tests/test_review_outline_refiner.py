"""Tests for review outline refiner (v0.4.0)."""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.review_outline_refiner import ReviewOutlineRefiner


def make_card(lid="LIT_001", theme="Pedagogy and Curriculum",
              findings=None, section_support=None):
    return {
        "literature_id": lid,
        "title": f"Test Paper {lid}",
        "authors": "Smith, J.",
        "year": 2024,
        "journal": "Design Studies",
        "review_theme": theme,
        "design_field": "Design Education",
        "research_object": "Design students using GAI tools",
        "research_problem": "Understanding GAI impact on design learning",
        "method": "Mixed Methods",
        "theory_framework": "Constructivism",
        "key_concepts": "GAI, design pedagogy",
        "theory_usage": "Framework for study design",
        "main_findings": findings or ["GAI supports ideation fluency", "Students report mixed attitudes"],
        "design_education_contribution": "Evidence for GAI curriculum integration",
        "design_practice_contribution": "Implications for design workflow",
        "design_methodology_contribution": "",
        "ai_hci_creativity_contribution": "",
        "stated_limitations": "Small sample",
        "inferred_limitations": "Single institution",
        "evidence_limitations": "Self-report data",
        "relevance_type": "educational",
        "section_support": section_support or ["3", "4.1"],
        "core_supporting_marginal": "core",
        "confidence": "high",
        "needs_manual_check": False,
    }


def test_assign_literature_to_sections():
    """Literature IDs are assigned to relevant sections."""
    refiner = ReviewOutlineRefiner()
    cards = [
        make_card("LIT_001", theme="Pedagogy and Curriculum",
                  findings=["GAI tools enhance ideation in design studios"]),
        make_card("LIT_002", theme="Ethics and Authorship",
                  findings=["Ethical concerns about AI-generated design work"]),
        make_card("LIT_003", theme="Human-AI Collaboration",
                  findings=["Human-AI co-creation transforms design process"]),
    ]

    outline = refiner.DEFAULT_OUTLINE_EN.copy()
    result = refiner.assign_literature_to_sections(outline, cards)

    # At least some sections should have literature IDs
    sections_with_ids = 0
    for section_key, subsections in result["sections"]:
        for sub_key, sub_desc, lit_ids in subsections:
            if lit_ids:
                sections_with_ids += 1

    assert sections_with_ids > 0, "No sections got literature IDs assigned"
    print("✓ test_assign_literature_to_sections passed")


def test_generate_outline_en():
    """English outline is generated and saved."""
    refiner = ReviewOutlineRefiner()
    cards = [make_card(f"LIT_{i:03d}") for i in range(5)]

    with tempfile.TemporaryDirectory() as tmpdir:
        path = refiner.generate_outline_en(cards, Path(tmpdir))

        assert path.exists()
        content = path.read_text(encoding="utf-8")
        assert "Generative AI in Design Education" in content
        assert "Introduction" in content
        assert "Thematic Synthesis" in content
        assert "Conclusion" in content
    print("✓ test_generate_outline_en passed")


def test_generate_outline_cn():
    """Chinese outline is generated and saved."""
    refiner = ReviewOutlineRefiner()
    cards = [make_card(f"LIT_{i:03d}") for i in range(5)]

    with tempfile.TemporaryDirectory() as tmpdir:
        path = refiner.generate_outline_cn(cards, Path(tmpdir))

        assert path.exists()
        content = path.read_text(encoding="utf-8")
        assert "设计教育" in content or "生成式人工智能" in content
    print("✓ test_generate_outline_cn passed")


def test_generate_section_evidence_map():
    """Section evidence map XLSX is generated."""
    refiner = ReviewOutlineRefiner()
    cards = [make_card(f"LIT_{i:03d}") for i in range(10)]

    with tempfile.TemporaryDirectory() as tmpdir:
        path = refiner.generate_section_evidence_map(cards, Path(tmpdir))

        assert path.exists()
        import pandas as pd
        df = pd.read_excel(path)
        assert "Section" in df.columns
        assert "Supporting_Literature_IDs" in df.columns
        assert "Evidence_Status" in df.columns
        assert len(df) > 0
    print("✓ test_generate_section_evidence_map passed")


def test_outline_contains_literature_ids():
    """Generated outline includes supporting literature IDs for each subsection."""
    refiner = ReviewOutlineRefiner()
    # Create cards with distinct keywords to ensure some matches
    cards = [
        make_card("LIT_001", theme="Pedagogy and Curriculum",
                  findings=["Studio pedagogy transformation with AI tools"]),
        make_card("LIT_002", theme="Pedagogy and Curriculum",
                  findings=["Design curriculum must adapt to GAI reality"]),
    ]

    outline = refiner.DEFAULT_OUTLINE_EN.copy()
    result = refiner.assign_literature_to_sections(outline, cards)

    # Check that at least one subsection has IDs
    all_ids = []
    for section_key, subsections in result["sections"]:
        for sub_key, sub_desc, lit_ids in subsections:
            all_ids.extend(lit_ids)

    assert len(all_ids) > 0, "No literature IDs in any section"
    print("✓ test_outline_contains_literature_ids passed")


def test_evidence_insufficient_sections():
    """Sections with no matching literature are marked 'Evidence insufficient'."""
    refiner = ReviewOutlineRefiner()
    # Cards with topic unrelated to outline sections
    cards = []

    with tempfile.TemporaryDirectory() as tmpdir:
        path = refiner.generate_section_evidence_map(cards, Path(tmpdir))
        import pandas as pd
        df = pd.read_excel(path)

        insufficient = df[df["Evidence_Status"] == "Insufficient"]
        assert len(insufficient) > 0, "Expected some sections to have insufficient evidence"
    print("✓ test_evidence_insufficient_sections passed")


def test_empty_cards():
    """Empty cards list generates valid outline without crashing."""
    refiner = ReviewOutlineRefiner()

    with tempfile.TemporaryDirectory() as tmpdir:
        path = refiner.generate_outline_en([], Path(tmpdir))
        assert path.exists()
    print("✓ test_empty_cards passed")


def test_set_context():
    """set_context updates topic and review type."""
    refiner = ReviewOutlineRefiner()
    refiner.set_context("New Topic", "Systematic Review")

    assert refiner.topic == "New Topic"
    assert refiner.review_type == "Systematic Review"
    print("✓ test_set_context passed")


if __name__ == "__main__":
    print("Running review outline refiner tests (v0.4.0)...\n")
    test_assign_literature_to_sections()
    test_generate_outline_en()
    test_generate_outline_cn()
    test_generate_section_evidence_map()
    test_outline_contains_literature_ids()
    test_evidence_insufficient_sections()
    test_empty_cards()
    test_set_context()
    print("\nAll review outline refiner tests passed! (8 tests)")
