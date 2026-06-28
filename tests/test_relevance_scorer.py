"""Tests for relevance scorer module."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.relevance_scorer import RelevanceScorer


def make_record(title="", abstract="", keywords="", doc_type="Journal Article", year=2024):
    """Helper to create a test record."""
    return {
        "title": title,
        "authors": "Smith, J.",
        "year": year,
        "journal": "Test Journal",
        "abstract": abstract,
        "keywords": keywords,
        "doi": "10.1234/test.1",
        "url": "",
        "source_database": "OpenAlex",
        "citation_count": 0,
        "open_access_status": "open",
        "pdf_url": "",
        "document_type": doc_type,
        "language": "en",
        "retrieved_at": "2024-01-01",
        "data_mode": "REAL",
        "retrieval_status": "OK",
        "source_url": "",
    }


def test_title_match_high_score():
    """Test title match gives +3 points."""
    scorer = RelevanceScorer()

    records = [
        make_record(
            title="Generative AI in Design Education: A New Framework",
            abstract="",
            keywords="",
        ),
    ]

    scorer.score_all(records)
    assert records[0]["Relevance_Score"] >= 3, \
        f"Expected score >= 3, got {records[0]['Relevance_Score']}"
    assert "title_match" in records[0]["Screening_Notes"]
    print("✓ test_title_match_high_score passed")


def test_abstract_match_scoring():
    """Test abstract keyword match adds score."""
    scorer = RelevanceScorer()

    records = [
        make_record(
            title="Some Generic Paper",
            abstract="This paper discusses design education and pedagogical approaches with generative AI tools.",
            keywords="",
        ),
    ]

    scorer.score_all(records)
    # Abstract match for "design education" or "generative AI" should give +2
    assert records[0]["Relevance_Score"] >= 2, \
        f"Expected score >= 2, got {records[0]['Relevance_Score']}"
    print("✓ test_abstract_match_scoring passed")


def test_keyword_match_scoring():
    """Test keyword field match adds score."""
    scorer = RelevanceScorer()

    records = [
        make_record(
            title="Some Paper",
            abstract="",
            keywords="design education, AI, pedagogy, human-computer interaction",
        ),
    ]

    scorer.score_all(records)
    assert records[0]["Relevance_Score"] >= 2, \
        f"Expected score >= 2, got {records[0]['Relevance_Score']}"
    assert "keyword" in records[0]["Screening_Notes"].lower()
    print("✓ test_keyword_match_scoring passed")


def test_non_design_penalty():
    """Test non-design terms impose negative penalties."""
    scorer = RelevanceScorer()

    records = [
        make_record(
            title="Clinical Trial Results for New Drug Treatment",
            abstract="medical treatment clinical trial patients drug efficacy placebo",
            keywords="medicine; clinical trial",
            doc_type="Journal Article",
        ),
    ]

    scorer.score_all(records)
    # Should be very low due to no design terms + possible non-design penalties
    assert records[0]["Relevance_Level"] in ("low", "exclude_candidate"), \
        f"Expected low/exclude, got {records[0]['Relevance_Level']} with score {records[0]['Relevance_Score']}"
    print("✓ test_non_design_penalty passed")


def test_threshold_classification():
    """Test score thresholds map to correct levels."""
    scorer = RelevanceScorer()

    # Create records with varying scores by manipulating content
    records = [
        make_record(
            title="Generative AI in Design Education",  # +3 title
            abstract="design education with AI tools",  # +2 abstract
            keywords="generative AI, design education",  # +2 keywords
        ),  # Expected: >= 7 → high
        make_record(
            title="Some Design Paper",
            abstract="design education approaches",
            keywords="",
        ),  # Expected: moderate → medium
        make_record(
            title="Medical Study of Cancer",
            abstract="patient outcomes clinical trial",
            keywords="medicine, oncology",
        ),  # Expected: low/exclude
    ]

    scorer.score_all(records)

    levels = [r["Relevance_Level"] for r in records]
    assert levels[0] == "high", f"Record 0 expected high, got {levels[0]}"
    assert levels[1] in ("medium", "low"), f"Record 1 got {levels[1]}"
    assert levels[2] in ("low", "exclude_candidate"), f"Record 2 got {levels[2]}"
    print("✓ test_threshold_classification passed")


def test_sample_data_handling():
    """Test SAMPLE data records get manual_check decision."""
    scorer = RelevanceScorer()

    records = [
        make_record(
            title="Generative AI in Design Education",
            abstract="design education with AI",
            keywords="generative AI, design",
        ),
    ]
    records[0]["data_mode"] = "SAMPLE"

    scorer.score_all(records)
    assert records[0]["Initial_Screening_Decision"] == "needs_manual_check", \
        f"Expected needs_manual_check, got {records[0]['Initial_Screening_Decision']}"
    assert "SAMPLE" in records[0]["Screening_Notes"]
    print("✓ test_sample_data_handling passed")


def test_document_type_bonus():
    """Test document type bonuses/penalties are applied."""
    scorer = RelevanceScorer()

    records = [
        make_record(
            title="Generative AI in Design Education",
            abstract="design education",
            keywords="AI, design",
            doc_type="Journal Article",
        ),
        make_record(
            title="AI Design Book Review",
            abstract="design education AI",
            keywords="AI",
            doc_type="Book Review",
        ),
    ]

    scorer.score_all(records)

    # Journal Article should score higher or equal to Book Review
    assert records[0]["Relevance_Score"] >= records[1]["Relevance_Score"], \
        f"Journal Article ({records[0]['Relevance_Score']}) should score >= Book Review ({records[1]['Relevance_Score']})"
    print("✓ test_document_type_bonus passed")


def test_stats_tracking():
    """Test scorer tracks statistics correctly."""
    scorer = RelevanceScorer()

    records = [
        make_record(
            title="Generative AI in Design Education",
            abstract="design education with AI",
            keywords="generative AI, design",
        ),
        make_record(
            title="Medical Study",
            abstract="clinical trial",
            keywords="medicine",
        ),
    ]

    scorer.score_all(records)

    assert scorer.stats["total_scored"] == 2
    assert scorer.stats["high"] + scorer.stats["medium"] + scorer.stats["low"] + scorer.stats["exclude_candidate"] == 2
    assert scorer.stats["average_score"] > 0
    print("✓ test_stats_tracking passed")


def test_empty_records():
    """Test empty record list handling."""
    scorer = RelevanceScorer()

    records = []
    scorer.score_all(records)

    assert scorer.stats["total_scored"] == 0
    assert scorer.stats["average_score"] == 0.0
    print("✓ test_empty_records passed")


if __name__ == "__main__":
    print("Running relevance scorer tests...\n")
    test_title_match_high_score()
    test_abstract_match_scoring()
    test_keyword_match_scoring()
    test_non_design_penalty()
    test_threshold_classification()
    test_sample_data_handling()
    test_document_type_bonus()
    test_stats_tracking()
    test_empty_records()
    print("\nAll relevance scorer tests passed!")
