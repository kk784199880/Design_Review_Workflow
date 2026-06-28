"""Tests for synthesis matrix builder (v0.4.0)."""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.synthesis_matrix_builder import SynthesisMatrixBuilder


def make_card(lid="LIT_001", theme="Pedagogy and Curriculum",
              method="Mixed Methods", theory="Constructivism",
              findings=None):
    return {
        "literature_id": lid,
        "title": f"Test Paper {lid}",
        "authors": "Smith, J.",
        "year": 2024,
        "journal": "Design Studies",
        "review_theme": theme,
        "design_field": "Design Education",
        "method": method,
        "theory_framework": theory,
        "theory_usage": "Used as conceptual framework",
        "key_concepts": "design, AI",
        "sample_data": "50 design students",
        "analysis_procedure": "Thematic analysis",
        "evidence_type": "empirical",
        "main_findings": findings or ["Finding 1", "Finding 2"],
        "design_education_contribution": "Test contribution to design education",
        "design_practice_contribution": "Test contribution to practice",
        "design_methodology_contribution": "",
        "ai_hci_creativity_contribution": "",
        "stated_limitations": "Small sample size",
        "inferred_limitations": "Single institution",
        "evidence_limitations": "Self-report data",
        "relevance_type": "educational",
        "section_support": ["3", "4.1"],
        "core_supporting_marginal": "core",
        "confidence": "high",
        "synthesis_notes": "",
        "needs_manual_check": False,
    }


def test_build_theme_synthesis():
    """Theme synthesis matrix has correct structure."""
    builder = SynthesisMatrixBuilder()
    cards = [
        make_card("LIT_001", "Pedagogy and Curriculum"),
        make_card("LIT_002", "Pedagogy and Curriculum"),
        make_card("LIT_003", "Ethics and Authorship"),
    ]

    df = builder.build_theme_synthesis(cards)

    assert "Theme" in df.columns
    assert "Literature_IDs" in df.columns
    assert len(df) >= 2  # At least 2 theme rows
    print("✓ test_build_theme_synthesis passed")


def test_build_method_matrix():
    """Method matrix has correct structure."""
    builder = SynthesisMatrixBuilder()
    cards = [
        make_card("LIT_001", method="Mixed Methods"),
        make_card("LIT_002", method="Survey"),
        make_card("LIT_003", method="Mixed Methods"),
    ]

    df = builder.build_method_matrix(cards)

    assert "Method_Category" in df.columns
    assert "Specific_Method" in df.columns
    assert "Literature_IDs" in df.columns
    assert len(df) >= 2
    print("✓ test_build_method_matrix passed")


def test_build_theory_matrix():
    """Theory framework matrix has correct structure."""
    builder = SynthesisMatrixBuilder()
    cards = [
        make_card("LIT_001", theory="Constructivism"),
        make_card("LIT_002", theory="Activity Theory"),
        make_card("LIT_003", theory=""),
    ]

    df = builder.build_theory_matrix(cards)

    assert "Theory_Framework" in df.columns
    assert "Literature_IDs" in df.columns
    # Empty theory should be excluded
    assert "" not in df["Theory_Framework"].values
    print("✓ test_build_theory_matrix passed")


def test_build_research_gap_matrix():
    """Research gap matrix has correct structure."""
    builder = SynthesisMatrixBuilder()
    cards = [make_card(f"LIT_{i:03d}") for i in range(10)]

    df = builder.build_research_gap_matrix(cards)

    assert "Research_Gap" in df.columns
    assert "Literature_IDs" in df.columns
    assert "Future_Direction" in df.columns
    assert len(df) >= 1
    print("✓ test_build_research_gap_matrix passed")


def test_build_future_agenda_matrix():
    """Future agenda matrix has correct structure."""
    builder = SynthesisMatrixBuilder()
    cards = [make_card(f"LIT_{i:03d}") for i in range(5)]

    df = builder.build_future_agenda_matrix(cards)

    assert "Future_Direction" in df.columns
    assert "Supporting_Literature_IDs" in df.columns
    assert "Possible_Research_Questions" in df.columns
    print("✓ test_build_future_agenda_matrix passed")


def test_build_design_relevance_matrix():
    """Design relevance matrix has correct structure."""
    builder = SynthesisMatrixBuilder()
    cards = [make_card(f"LIT_{i:03d}") for i in range(10)]

    df = builder.build_design_relevance_matrix(cards)

    assert "Design_Relevance_Type" in df.columns
    assert "Literature_IDs" in df.columns
    assert len(df) == 5  # 5 relevance types
    print("✓ test_build_design_relevance_matrix passed")


def test_build_evidence_index():
    """Evidence index maps claims to literature."""
    builder = SynthesisMatrixBuilder()
    cards = [
        make_card("LIT_001", findings=["GAI enhances ideation", "Students benefit from AI tools"]),
        make_card("LIT_002", findings=["Integration challenges persist"]),
    ]

    df = builder.build_evidence_index(cards)

    assert "Claim_ID" in df.columns
    assert "Claim" in df.columns
    assert "Supporting_Literature_IDs" in df.columns
    assert len(df) == 3  # 2 + 1 findings
    print("✓ test_build_evidence_index passed")


def test_build_all_matrices():
    """build_all generates all 7 matrices."""
    builder = SynthesisMatrixBuilder()
    cards = [make_card(f"LIT_{i:03d}") for i in range(10)]

    with tempfile.TemporaryDirectory() as tmpdir:
        paths = builder.build_all(cards, Path(tmpdir))

        assert len(paths) == 7
        for name in ["theme_synthesis_matrix", "method_matrix",
                     "theory_framework_matrix", "research_gap_matrix",
                     "future_agenda_matrix", "design_relevance_matrix",
                     "evidence_index"]:
            assert name in paths
            assert paths[name].exists()
    print("✓ test_build_all_matrices passed")


def test_empty_cards():
    """Empty cards list produces empty matrices without crashing."""
    builder = SynthesisMatrixBuilder()

    df_theme = builder.build_theme_synthesis([])
    assert len(df_theme) == 0

    df_method = builder.build_method_matrix([])
    assert len(df_method) == 0

    df_theory = builder.build_theory_matrix([])
    assert len(df_theory) == 0

    df_gap = builder.build_research_gap_matrix([])
    assert len(df_gap) == 7  # Predefined gaps

    df_agenda = builder.build_future_agenda_matrix([])
    assert len(df_agenda) == 7  # Predefined directions

    df_design = builder.build_design_relevance_matrix([])
    assert len(df_design) == 5  # Predefined types

    df_evidence = builder.build_evidence_index([])
    assert len(df_evidence) == 0

    print("✓ test_empty_cards passed")


def test_method_categorization():
    """Method categorization works correctly."""
    builder = SynthesisMatrixBuilder()
    assert builder._categorize_method("Systematic Review") == "Review/Synthesis"
    assert builder._categorize_method("Survey") == "Survey"
    assert builder._categorize_method("Quasi-experiment") == "Experimental"
    assert builder._categorize_method("Case Study") == "Case Study"
    assert builder._categorize_method("Semi-structured Interview") == "Qualitative"
    assert builder._categorize_method("Mixed Methods") == "Mixed Methods"
    assert builder._categorize_method("Content Analysis") == "Content Analysis"
    assert builder._categorize_method("Unknown Method") == "Other"
    print("✓ test_method_categorization passed")


if __name__ == "__main__":
    print("Running synthesis matrix builder tests (v0.4.0)...\n")
    test_build_theme_synthesis()
    test_build_method_matrix()
    test_build_theory_matrix()
    test_build_research_gap_matrix()
    test_build_future_agenda_matrix()
    test_build_design_relevance_matrix()
    test_build_evidence_index()
    test_build_all_matrices()
    test_empty_cards()
    test_method_categorization()
    print("\nAll synthesis matrix builder tests passed! (10 tests)")
