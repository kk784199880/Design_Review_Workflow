"""Tests for classifier module."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.classifier import Classifier


def make_record(title="", abstract="", keywords=""):
    """Helper to create a test record."""
    return {
        "title": title,
        "authors": "Smith, J.",
        "year": 2024,
        "journal": "Test Journal",
        "abstract": abstract,
        "keywords": keywords,
        "doi": "10.1234/test.1",
        "url": "",
        "source_database": "OpenAlex",
        "citation_count": 0,
        "open_access_status": "open",
        "pdf_url": "",
        "document_type": "Journal Article",
        "language": "en",
        "retrieved_at": "2024-01-01",
        "data_mode": "REAL",
        "retrieval_status": "OK",
        "source_url": "",
    }


def test_theme_classification():
    """Test theme classification from keywords."""
    classifier = Classifier()

    records = [
        make_record(
            title="Generative AI in Design Education: A Systematic Review",
            abstract="This paper examines the integration of generative artificial intelligence tools "
                     "in design education contexts, analyzing student learning outcomes and pedagogical approaches.",
            keywords="generative AI; design education; design pedagogy; systematic review",
        ),
    ]

    classifier.classify_all(records)

    assert records[0]["Review_Theme"] != "Unclassified", \
        f"Expected a theme, got {records[0]['Review_Theme']}"
    assert records[0]["Classification_Confidence"] in ("HIGH", "MEDIUM", "LOW", "UNCERTAIN")
    print("✓ test_theme_classification passed")


def test_method_classification():
    """Test method classification from keywords."""
    classifier = Classifier()

    records = [
        make_record(
            title="A Mixed-Methods Study of Design Education",
            abstract="This mixed-methods study employs surveys and interviews with design students "
                     "to evaluate the impact of AI tools on learning outcomes.",
            keywords="mixed methods; survey; interview; design education",
        ),
    ]

    classifier.classify_all(records)

    assert records[0]["Research_Method"] != "Unclear", \
        f"Expected a method, got {records[0]['Research_Method']}"
    print("✓ test_method_classification passed")


def test_theory_classification():
    """Test theory/framework classification from keywords."""
    classifier = Classifier()

    records = [
        make_record(
            title="Constructivist Approaches to AI-Enhanced Design Learning",
            abstract="Drawing on constructivist learning theory and distributed cognition, "
                     "this paper develops a framework for AI-augmented design pedagogy.",
            keywords="constructivism; distributed cognition; design pedagogy; learning theory",
        ),
    ]

    classifier.classify_all(records)

    assert records[0]["Theory_Framework"] != "Unclear", \
        f"Expected a theory, got {records[0]['Theory_Framework']}"
    print("✓ test_theory_classification passed")


def test_unclassified_records():
    """Test records with no matching keywords get unclassified/unclear."""
    classifier = Classifier()

    records = [
        make_record(
            title="XYZ Nonsense Terms ABC",
            abstract="blarg flarg zzzz qwerty",
            keywords="foo; bar; baz",
        ),
    ]

    classifier.classify_all(records)

    assert records[0]["Review_Theme"] == "Unclassified", \
        f"Expected Unclassified, got {records[0]['Review_Theme']}"
    assert records[0]["Research_Method"] == "Unclear", \
        f"Expected Unclear, got {records[0]['Research_Method']}"
    assert records[0]["Theory_Framework"] == "Unclear", \
        f"Expected Unclear, got {records[0]['Theory_Framework']}"
    assert records[0]["Classification_Confidence"] == "UNCERTAIN"
    assert "No_keyword_matches" in records[0]["Classification_Notes"]
    print("✓ test_unclassified_records passed")


def test_confidence_high():
    """Test HIGH confidence classification with many keyword matches."""
    classifier = Classifier()

    records = [
        make_record(
            title="Generative AI Design Education Pedagogy Constructivism Creativity",
            abstract="generative AI design education pedagogy constructivism creativity "
                     "artificial intelligence design learning mixed methods survey case study",
            keywords="generative AI; design education; design pedagogy; constructivism; "
                     "creativity; mixed methods; human-computer interaction",
        ),
    ]

    classifier.classify_all(records)

    confidence = records[0]["Classification_Confidence"]
    # With many keyword matches should be at least MEDIUM
    assert confidence in ("HIGH", "MEDIUM"), \
        f"Expected HIGH or MEDIUM confidence, got {confidence}"
    print("✓ test_confidence_high passed")


def test_stats_tracking():
    """Test classifier tracks statistics correctly."""
    classifier = Classifier()

    records = [
        make_record(
            title="Generative AI in Design Education",
            abstract="design education pedagogy creativity",
            keywords="design; AI; education",
        ),
        make_record(
            title="XYZ Nonsense",
            abstract="blarg flarg",
            keywords="foo; bar",
        ),
    ]

    classifier.classify_all(records)

    assert classifier.stats["total"] == 2
    assert classifier.stats["theme_classified"] == 1  # First record
    assert classifier.stats["theme_classified"] + (2 - classifier.stats["theme_classified"]) == 2
    print("✓ test_stats_tracking passed")


def test_sample_data_notes():
    """Test SAMPLE data records get SAMPLE_DATA note."""
    classifier = Classifier()

    records = [
        make_record(
            title="Generative AI in Design Education",
            abstract="design pedagogy",
            keywords="AI; design",
        ),
    ]
    records[0]["data_mode"] = "SAMPLE"

    classifier.classify_all(records)

    assert "SAMPLE_DATA" in records[0]["Classification_Notes"], \
        f"Expected SAMPLE_DATA in notes, got {records[0]['Classification_Notes']}"
    print("✓ test_sample_data_notes passed")


def test_all_fields_populated():
    """Test classification populates all expected fields."""
    classifier = Classifier()

    records = [make_record(title="Generative AI in Design Education", abstract="design", keywords="AI, design")]

    classifier.classify_all(records)

    expected_fields = [
        "Review_Theme", "Research_Method", "Theory_Framework",
        "Classification_Confidence", "Classification_Notes",
    ]
    for field in expected_fields:
        assert field in records[0], f"Missing field: {field}"
        assert records[0][field], f"Empty field: {field}"
    print("✓ test_all_fields_populated passed")


if __name__ == "__main__":
    print("Running classifier tests...\n")
    test_theme_classification()
    test_method_classification()
    test_theory_classification()
    test_unclassified_records()
    test_confidence_high()
    test_stats_tracking()
    test_sample_data_notes()
    test_all_fields_populated()
    print("\nAll classifier tests passed!")
