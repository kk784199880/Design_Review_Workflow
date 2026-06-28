"""Tests for PRISMA builder module."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.prisma_builder import PRISMABuilder


def make_record(title="Test Paper", source="OpenAlex", relevance="high", oa="open", year=2024):
    """Helper to create a test record."""
    return {
        "title": title,
        "authors": "Smith, J.",
        "year": year,
        "journal": "Test Journal",
        "abstract": "Test abstract",
        "keywords": "test",
        "doi": "10.1234/test.1",
        "url": "",
        "source_database": source,
        "citation_count": 10,
        "open_access_status": oa,
        "pdf_url": "",
        "document_type": "Journal Article",
        "language": "en",
        "retrieved_at": "2024-01-01",
        "data_mode": "REAL",
        "retrieval_status": "OK",
        "source_url": "",
        "Relevance_Level": relevance,
        "Relevance_Score": 8 if relevance == "high" else (5 if relevance == "medium" else 1),
        "Initial_Screening_Decision": "include_candidate" if relevance in ("high", "medium") else "maybe",
    }


def test_statistics_calculation():
    """Test PRISMA statistics are calculated correctly."""
    builder = PRISMABuilder()

    records = [
        make_record("Paper A", source="OpenAlex", relevance="high", oa="open"),
        make_record("Paper B", source="OpenAlex", relevance="medium", oa="open"),
        make_record("Paper C", source="Crossref", relevance="high", oa="closed"),
        make_record("Paper D", source="Semantic Scholar", relevance="low", oa="open"),
        make_record("Paper E", source="OpenAlex", relevance="exclude_candidate", oa="closed"),
    ]

    dedup_stats = {
        "total_input": 6,
        "total_duplicates": 1,
        "unique_output": 5,
    }

    s = builder._calculate_statistics(records, dedup_stats=dedup_stats)
    assert s["db_openalex"] == 3, f"Expected 3 OpenAlex, got {s['db_openalex']}"
    assert s["db_crossref"] == 1, f"Expected 1 Crossref, got {s['db_crossref']}"
    assert s["db_semantic_scholar"] == 1, f"Expected 1 S2, got {s['db_semantic_scholar']}"
    assert s["total_identified"] == 5, f"Expected 5 total, got {s['total_identified']}"
    assert s["before_dedup"] == 6, f"Expected 6 before, got {s['before_dedup']}"
    assert s["duplicates_removed"] == 1
    assert s["after_dedup"] == 5
    assert s["high_relevance"] == 2
    assert s["medium_relevance"] == 1
    assert s["low_relevance"] == 1
    assert s["excluded_by_rule"] == 1
    assert s["sought_fulltext"] == 4, f"Expected 4 sought, got {s['sought_fulltext']}"
    assert s["oa_available"] == 3
    assert s["oa_unavailable"] == 2
    assert s["final_candidates"] == 3, f"Expected 3 final, got {s['final_candidates']}"
    print("✓ test_statistics_calculation passed")


def test_xlsx_output():
    """Test PRISMA XLSX output."""
    import tempfile

    builder = PRISMABuilder()

    records = [
        make_record("Paper A", source="OpenAlex", relevance="high", oa="open"),
        make_record("Paper B", source="Crossref", relevance="medium", oa="closed"),
    ]

    dedup_stats = {"total_input": 2, "total_duplicates": 0, "unique_output": 2}
    builder._calculate_statistics(records, dedup_stats=dedup_stats)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        path = builder._build_xlsx(tmpdir)
        if path != Path("."):  # pandas available
            assert path.exists()
            assert path.suffix == ".xlsx"
    print("✓ test_xlsx_output passed")


def test_md_output():
    """Test PRISMA markdown output contains key sections."""
    import tempfile

    builder = PRISMABuilder()

    records = [
        make_record("Paper A", source="OpenAlex", relevance="high", oa="open"),
    ]

    dedup_stats = {"total_input": 1, "total_duplicates": 0, "unique_output": 1}
    builder._calculate_statistics(records, dedup_stats=dedup_stats)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        path = builder._build_md(tmpdir)
        assert path.exists()
        content = path.read_text(encoding="utf-8")
        assert "Identification" in content
        assert "Screening" in content
        assert "Eligibility" in content
        assert "Included" in content
        assert "OpenAlex" in content
    print("✓ test_md_output passed")


def test_svg_output():
    """Test PRISMA SVG output is valid XML/SVG."""
    import tempfile

    builder = PRISMABuilder()

    records = [
        make_record("Paper A", source="OpenAlex", relevance="high", oa="open"),
        make_record("Paper B", source="Crossref", relevance="medium", oa="closed"),
    ]

    dedup_stats = {"total_input": 2, "total_duplicates": 0, "unique_output": 2}
    builder._calculate_statistics(records, dedup_stats=dedup_stats)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        path = builder._build_svg(tmpdir)
        assert path.exists()
        content = path.read_text(encoding="utf-8")
        assert "xmlns" in content
        assert "<svg" in content
        assert "Identification" in content
        assert "Screening" in content
        assert "Eligibility" in content
        assert "Included" in content
        assert "Final candidates" in content
    print("✓ test_svg_output passed")


def test_empty_records():
    """Test PRISMA builder with empty records."""
    builder = PRISMABuilder()

    dedup_stats = {"total_input": 0, "total_duplicates": 0, "unique_output": 0}
    s = builder._calculate_statistics([], dedup_stats=dedup_stats)
    assert s["total_identified"] == 0
    assert s["final_candidates"] == 0
    assert s["high_relevance"] == 0
    print("✓ test_empty_records passed")


def test_full_build_prisma():
    """Test the full build_prisma method returns all three paths."""
    import tempfile

    builder = PRISMABuilder()

    records = [
        make_record("Paper A", source="OpenAlex", relevance="high", oa="open"),
        make_record("Paper B", source="Crossref", relevance="medium", oa="closed"),
    ]

    dedup_stats = {"total_input": 2, "total_duplicates": 0, "unique_output": 2}

    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        paths = builder.build_prisma(records, tmpdir, dedup_stats=dedup_stats)

        assert "xlsx" in paths
        assert "md" in paths
        assert "svg" in paths
        if paths["xlsx"] != Path("."):
            assert paths["xlsx"].exists()
        assert paths["md"].exists()
        assert paths["svg"].exists()
    print("✓ test_full_build_prisma passed")


def test_other_sources_count():
    """Test Local_Import records are counted as other_sources."""
    builder = PRISMABuilder()

    records = [
        make_record("Paper A", source="OpenAlex", relevance="high", oa="open"),
        make_record("Imported", source="Local_Import", relevance="high", oa="open"),
    ]

    s = builder._calculate_statistics(records)

    assert s["other_sources"] == 1
    print("✓ test_other_sources_count passed")


if __name__ == "__main__":
    print("Running PRISMA builder tests...\n")
    test_statistics_calculation()
    test_xlsx_output()
    test_md_output()
    test_svg_output()
    test_empty_records()
    test_full_build_prisma()
    test_other_sources_count()
    print("\nAll PRISMA builder tests passed!")
