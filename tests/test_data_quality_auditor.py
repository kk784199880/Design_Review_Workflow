"""Tests for data quality auditor module (v0.3.1)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.data_quality_auditor import DataQualityAuditor


def make_record(title="Test Paper", authors="Smith, J.", year=2024, doi="10.1234/test.1",
                abstract="Test abstract", journal="Test Journal", source="OpenAlex",
                language="en", doc_type="Journal Article"):
    """Helper to create a test record."""
    return {
        "title": title,
        "authors": authors,
        "year": year,
        "journal": journal,
        "abstract": abstract,
        "keywords": "test; audit",
        "doi": doi,
        "url": "https://example.com",
        "source_database": source,
        "citation_count": 10,
        "open_access_status": "open",
        "pdf_url": "",
        "document_type": doc_type,
        "language": language,
        "retrieved_at": "2024-01-01",
        "data_mode": "REAL",
        "retrieval_status": "OK",
        "source_url": "https://example.com",
    }


def test_field_completeness():
    """Test field completeness calculation."""
    auditor = DataQualityAuditor()

    records = [
        make_record(title="Paper A", doi="10.1234/test.1"),
        make_record(title="Paper B", doi=""),  # missing DOI
        make_record(title="", doi="10.1234/test.3"),  # missing title — removed by clean
    ]

    report = auditor.audit(records)

    fc = report["field_completeness"]
    assert fc["title"]["filled"] == 2, f"Expected 2 titles, got {fc['title']['filled']}"
    assert fc["doi"]["filled"] == 2, f"Expected 2 DOIs, got {fc['doi']['filled']}"
    assert fc["abstract"]["filled"] == 3, f"Expected 3 abstracts, got {fc['abstract']['filled']}"
    print("✓ test_field_completeness passed")


def test_doi_quality_audit():
    """Test DOI quality audit detects valid/invalid/missing."""
    auditor = DataQualityAuditor()

    records = [
        make_record(title="Valid DOI", doi="10.1234/test.1"),
        make_record(title="Invalid DOI", doi="not-a-doi"),
        make_record(title="Missing DOI", doi=""),
    ]

    report = auditor.audit(records)

    doi_q = report["doi_quality"]
    assert doi_q["valid"] == 1, f"Expected 1 valid, got {doi_q['valid']}"
    assert doi_q["invalid"] == 1, f"Expected 1 invalid, got {doi_q['invalid']}"
    assert doi_q["missing"] == 1, f"Expected 1 missing, got {doi_q['missing']}"
    print("✓ test_doi_quality_audit passed")


def test_year_distribution():
    """Test year distribution calculation."""
    auditor = DataQualityAuditor()

    records = [
        make_record(title="Paper 2020", year=2020),
        make_record(title="Paper 2022", year=2022),
        make_record(title="Paper 2024", year=2024),
        make_record(title="Paper 2024b", year=2024),
    ]

    report = auditor.audit(records)

    yd = report["year_distribution"]
    assert yd["min"] == 2020
    assert yd["max"] == 2024
    assert yd["missing"] == 0
    assert yd["distribution"]["2024"] == 2
    print("✓ test_year_distribution passed")


def test_validity_checks():
    """Test value validity checks detect issues."""
    auditor = DataQualityAuditor()

    records = [
        make_record(title="OK Paper", abstract="A good abstract with sufficient length for testing."),
        make_record(title="Ab", abstract="Short"),  # short title + short abstract
        make_record(title="ALL CAPS TITLE THAT IS VERY LONG AND SUSPICIOUS", abstract="Normal abstract for testing the validity checker."),
    ]

    report = auditor.audit(records)

    vc = report["validity_checks"]
    assert vc["short_title_under_10_chars"] >= 1, f"Should detect short title, got {vc}"
    assert vc["all_caps_titles"] >= 1, f"Should detect all caps, got {vc}"
    print("✓ test_validity_checks passed")


def test_language_distribution():
    """Test language distribution counting."""
    auditor = DataQualityAuditor()

    records = [
        make_record(title="EN Paper", language="en"),
        make_record(title="EN Paper 2", language="en"),
        make_record(title="ZH Paper", language="zh"),
    ]

    report = auditor.audit(records)

    ld = report["language_distribution"]
    assert ld.get("en") == 2
    assert ld.get("zh") == 1
    print("✓ test_language_distribution passed")


def test_source_distribution():
    """Test source distribution counting."""
    auditor = DataQualityAuditor()

    records = [
        make_record(title="OA Paper", source="OpenAlex"),
        make_record(title="CR Paper", source="Crossref"),
        make_record(title="S2 Paper", source="Semantic Scholar"),
        make_record(title="OA Paper 2", source="OpenAlex"),
    ]

    report = auditor.audit(records)

    sd = report["source_distribution"]
    assert sd.get("OpenAlex") == 2
    assert sd.get("Crossref") == 1
    assert sd.get("Semantic Scholar") == 1
    print("✓ test_source_distribution passed")


def test_empty_records():
    """Test audit with empty records."""
    auditor = DataQualityAuditor()
    report = auditor.audit([])
    assert report["total_records"] == 0
    assert "error" in report
    print("✓ test_empty_records passed")


def test_report_save():
    """Test audit report save to markdown."""
    import tempfile

    auditor = DataQualityAuditor()
    records = [make_record(title="Test Paper", doi="10.1234/test.1")]
    report = auditor.audit(records)

    with tempfile.TemporaryDirectory() as tmpdir:
        path = auditor.save_report(report, Path(tmpdir))
        assert path.exists()
        content = path.read_text(encoding="utf-8")
        assert "Data Quality Audit Report" in content
        assert "Test Paper" in content or "Field Completeness" in content
    print("✓ test_report_save passed")


def test_suspicious_patterns():
    """Test detection of suspicious patterns."""
    auditor = DataQualityAuditor()

    records = [
        make_record(title="The Impact of Generative AI on Design Education Curriculum Development", doi="10.1234/a.1"),
        make_record(title="The Impact of Generative AI on Design Education Curriculum Developments", doi="10.1234/a.2"),
        make_record(title="Paper With No URL", doi=""),
    ]
    records[2]["url"] = ""
    records[2]["source_url"] = ""

    report = auditor.audit(records)

    sp = report.get("suspicious_patterns", [])
    # Should detect near-duplicate titles or no-identifier records
    assert len(sp) >= 1, f"Expected at least 1 suspicious pattern, got {len(sp)}"
    print("✓ test_suspicious_patterns passed")


def test_quality_score():
    """Test overall quality score calculation."""
    auditor = DataQualityAuditor()

    # All good records
    records = [
        make_record(title=f"Paper {i}", doi=f"10.1234/test.{i}", year=2020 + i)
        for i in range(5)
    ]

    report = auditor.audit(records)
    score = report["overall_quality_score"]
    assert score in ("A", "B", "C", "D", "F"), f"Invalid score: {score}"
    # With all fields filled, should be A
    assert score == "A", f"Expected A with all fields, got {score}"
    print("✓ test_quality_score passed")


if __name__ == "__main__":
    print("Running data quality auditor tests (v0.3.1)...\n")
    test_field_completeness()
    test_doi_quality_audit()
    test_year_distribution()
    test_validity_checks()
    test_language_distribution()
    test_source_distribution()
    test_empty_records()
    test_report_save()
    test_suspicious_patterns()
    test_quality_score()
    print("\nAll data quality auditor tests passed!")
