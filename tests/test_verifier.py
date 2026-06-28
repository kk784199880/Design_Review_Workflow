"""Tests for verifier module."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.verifier import Verifier


def make_record(title="Test Paper", authors="Smith, J.", year=2024, doi=""):
    """Helper to create a test record."""
    return {
        "title": title,
        "authors": authors,
        "year": year,
        "journal": "Test Journal",
        "abstract": "Test abstract",
        "keywords": "test; verification",
        "doi": doi,
        "url": "",
        "source_database": "OpenAlex",
        "citation_count": 0,
        "open_access_status": "unknown",
        "pdf_url": "",
        "document_type": "Journal Article",
        "language": "en",
        "retrieved_at": "2024-01-01",
        "data_mode": "REAL",
        "retrieval_status": "OK",
        "source_url": "",
    }


def test_doi_format_validation():
    """Test DOI format validation marks invalid DOIs."""
    verifier = Verifier()

    records = [
        make_record(title="Valid DOI", doi="10.1234/test.1"),
        make_record(title="Invalid DOI", doi="not-a-doi"),
        make_record(title="No DOI", doi=""),
    ]

    verifier.verify_all(records)

    # Valid DOI should pass
    assert records[0]["verification_status"] == "verified_basic"
    # Invalid DOI should be flagged — verification_status contains issue
    assert records[1]["verification_status"] != "verified_basic"
    assert "invalid_doi" in records[1]["verification_status"]
    # Missing DOI should be noted
    assert "missing_doi" in records[2]["verification_status"]
    print("✓ test_doi_format_validation passed")


def test_missing_fields_detection():
    """Test detection of missing fields."""
    verifier = Verifier()

    records = [
        make_record(title="Complete Paper", doi="10.1234/test.1"),
        make_record(title="", doi="10.1234/test.2"),  # missing title
    ]

    verifier.verify_all(records)

    # Complete record should pass
    assert records[0]["verification_status"] == "verified_basic"
    # Missing title should be flagged
    assert records[1]["verification_status"] != "verified_basic"
    print("✓ test_missing_fields_detection passed")


def test_sample_data_flagging():
    """Test SAMPLE data records are tracked in sample_only stats."""
    verifier = Verifier()

    real = make_record(title="Real Paper", doi="10.1234/real.1")
    sample = make_record(title="Sample Paper", doi="10.1234/sample.1")
    sample["source_database"] = "SAMPLE_DATA"
    sample["data_mode"] = "SAMPLE"
    sample["retrieval_status"] = "SAMPLE"

    records = [real, sample]
    verifier.verify_all(records)

    # Real should be verified
    assert records[0]["verification_status"] == "verified_basic"
    # Sample is tracked in stats
    assert verifier.stats["sample_only"] >= 1
    print("✓ test_sample_data_flagging passed")


def test_all_records_processed():
    """Test all records receive verification fields."""
    verifier = Verifier()

    records = [
        make_record(title=f"Paper {i}", doi=f"10.1234/test.{i}")
        for i in range(5)
    ]

    verifier.verify_all(records)

    for r in records:
        assert "verification_status" in r
        assert r["verification_status"] in (
            "verified_basic", "missing_doi", "invalid_doi_format",
        ) or "missing" in r["verification_status"] or "invalid" in r["verification_status"]

    assert verifier.stats["total_verified"] == 5
    print("✓ test_all_records_processed passed")


def test_report_generation():
    """Test report generation creates a file."""
    import tempfile

    verifier = Verifier()
    records = [make_record(title="Paper", doi="10.1234/test.1")]
    verifier.verify_all(records)

    with tempfile.TemporaryDirectory() as tmpdir:
        path = verifier.generate_report(Path(tmpdir))
        assert path.exists()
        content = path.read_text()
        assert "Verification Report" in content
    print("✓ test_report_generation passed")


if __name__ == "__main__":
    print("Running verifier tests...\n")
    test_doi_format_validation()
    test_missing_fields_detection()
    test_sample_data_flagging()
    test_all_records_processed()
    test_report_generation()
    print("\nAll verifier tests passed!")
