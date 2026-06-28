"""Tests for deduplicator module (v0.3.2: conservative 5-level dedup)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.deduplicator import Deduplicator


def make_record(title, authors="Smith, J.", year=2024, doi="", journal="Test Journal", source="OpenAlex"):
    """Helper to create a test record."""
    return {
        "title": title,
        "authors": authors,
        "year": year,
        "journal": journal,
        "abstract": "Test abstract",
        "keywords": "test; deduplication",
        "doi": doi,
        "url": "",
        "source_database": source,
        "citation_count": 0,
        "open_access_status": "unknown",
        "pdf_url": "",
        "document_type": "article",
        "language": "en",
        "retrieved_at": "2024-01-01",
    }


def test_doi_dedup():
    """Test deduplication by DOI (Level 1)."""
    dedup = Deduplicator()

    records = [
        make_record("Paper A", doi="10.1234/test.1", authors="Smith, J.", year=2024),
        make_record("Paper A (duplicate)", doi="10.1234/test.1", authors="Smith, J.", year=2024),
        make_record("Paper B", doi="10.1234/test.2", authors="Jones, M.", year=2023),
    ]

    unique, duplicates, report = dedup.deduplicate(records)

    assert len(unique) == 2, f"Expected 2 unique, got {len(unique)}"
    assert len(duplicates) == 1, f"Expected 1 duplicate, got {len(duplicates)}"
    assert report["deduplication_report"]["statistics"]["level_1_doi_duplicates"] == 1
    print("✓ test_doi_dedup passed")


def test_doi_normalization_variants():
    """Test DOI normalization handles various formats."""
    dedup = Deduplicator()

    records = [
        make_record("Paper A", doi="10.1234/test.1"),
        make_record("Paper A v2", doi="https://doi.org/10.1234/test.1"),
        make_record("Paper A v3", doi="http://dx.doi.org/10.1234/test.1"),
        make_record("Paper A v4", doi="DOI: 10.1234/test.1"),
        make_record("Paper A v5", doi="10.1234/test.1."),  # trailing period
    ]

    unique, duplicates, report = dedup.deduplicate(records)

    assert len(unique) == 1, f"Expected 1 unique, got {len(unique)}"
    assert len(duplicates) == 4, f"Expected 4 duplicates, got {len(duplicates)}"
    print("✓ test_doi_normalization_variants passed")


def test_title_dedup():
    """Test deduplication by normalized title (Level 2)."""
    dedup = Deduplicator()

    records = [
        make_record("The Impact of Generative AI on Design Education", authors="Smith, J.", year=2024),
        make_record("The Impact of Generative AI on Design Education!", authors="Johnson, P.", year=2023),
        make_record("A Different Paper About Other Things", authors="Jones, M.", year=2022),
    ]

    unique, duplicates, report = dedup.deduplicate(records)
    assert len(unique) == 2, f"Expected 2 unique, got {len(unique)}"
    assert report["deduplication_report"]["statistics"]["level_2_title_duplicates"] == 1
    print("✓ test_title_dedup passed")


def test_title_similarity_year_dedup():
    """Test L3: title similarity >= 0.94 + same year → confirmed duplicate."""
    dedup = Deduplicator()

    records = [
        make_record(
            "The Impact of Generative Artificial Intelligence on Design Education Curriculum",
            authors="Brown, K.", year=2024, journal="Design Journal"
        ),
        make_record(
            "The Impact of Generative Artificial Intelligence on Design Education Curricula",
            authors="Wilson, N.", year=2024, journal="Design Journal"
        ),
        make_record(
            "Something Completely Different About Other Topics",
            authors="Taylor, S.", year=2023, journal="Other Journal"
        ),
    ]

    unique, duplicates, report = dedup.deduplicate(records)

    # First two have very similar titles (~0.98) and same year → L3 confirmed duplicate
    assert len(unique) == 2, f"Expected 2 unique, got {len(unique)}"
    assert len(duplicates) == 1, f"Expected 1 duplicate, got {len(duplicates)}"
    assert report["deduplication_report"]["statistics"]["level_3_title_similarity_year_duplicates"] == 1
    print("✓ test_title_similarity_year_dedup passed")


def test_title_author_year_dedup():
    """Test L4: title similarity >= 0.90 + same first author + year ±1 → confirmed duplicate."""
    dedup = Deduplicator()

    records = [
        make_record(
            "A Comprehensive Framework for Design Education Assessment Methods",
            authors="Johnson, P.; Lee, S.", year=2024, journal="Design Studies"
        ),
        make_record(
            "A Comprehensive Framework for Design Education Assessment Methodology",
            authors="Johnson, P.; Kim, T.", year=2025, journal="Design Studies"
        ),
        make_record(
            "Investigating Student Creativity in Online Learning Environments",
            authors="Smith, J.; Davis, L.", year=2024, journal="Design Studies"
        ),
    ]

    unique, duplicates, report = dedup.deduplicate(records)

    # First two: title sim ~0.97 >= 0.94, same year... wait L3 catches this first.
    # Actually L3 requires same year. records[0].year=2024, records[1].year=2025 → L3 skips.
    # L4: title sim ~0.97 >= 0.90, same first author "johnson p", year 2024/2025 diff=1 ≤ 1 → confirmed
    assert len(unique) == 2, f"Expected 2 unique, got {len(unique)}"
    assert len(duplicates) == 1, f"Expected 1 duplicate, got {len(duplicates)}"
    assert report["deduplication_report"]["statistics"]["level_4_title_author_year_duplicates"] == 1
    print("✓ test_title_author_year_dedup passed")


def test_fuzzy_title_dedup():
    """Test L4 with high-similarity titles (different first author, same year)."""
    dedup = Deduplicator()

    records = [
        make_record(
            "The Impact of Generative Artificial Intelligence on Design Education Curriculum",
            authors="Brown, K.; Davis, L.", year=2024, journal="Design Journal"
        ),
        make_record(
            "The Impact of Generative Artificial Intelligence on Design Education Curricula",
            authors="Wilson, N.; Davis, L.", year=2024, journal="Design Journal"
        ),
        make_record(
            "Something Completely Different About Other Topics",
            authors="Taylor, S.", year=2023, journal="Other Journal"
        ),
    ]

    unique, duplicates, report = dedup.deduplicate(records)

    # First two: title sim ~0.98 >= 0.94 + same year → L3 confirmed
    assert len(unique) == 2, f"Expected 2 unique, got {len(unique)}"
    assert len(duplicates) == 1, f"Expected 1 duplicate, got {len(duplicates)}"
    # Caught at L3 since title similarity is very high and same year
    assert report["deduplication_report"]["statistics"]["level_3_title_similarity_year_duplicates"] == 1
    print("✓ test_fuzzy_title_dedup passed")


def test_author_year_journal_dedup():
    """Test L5: DOI missing + title similarity >= 0.88 + same journal + year."""
    dedup = Deduplicator()

    records = [
        make_record(
            "Short Title Alpha Beta Gamma Delta Epsilon", doi="",
            authors="Johnson, P.", year=2024, journal="Design Studies"
        ),
        make_record(
            "Short Title Alpha Beta Gamma Delta Zeta", doi="",
            authors="Smith, J.", year=2024, journal="Design Studies"
        ),
        make_record(
            "Completely Unrelated Paper Title Here", doi="",
            authors="Williams, K.", year=2023, journal="Other Venue"
        ),
    ]

    unique, duplicates, report = dedup.deduplicate(records)

    # First two: no DOI, title sim ~0.91 >= 0.88 L5 threshold, same journal+year
    # Different first authors so L4 doesn't match
    # Title sim ~0.91 < 0.94 so L3 doesn't match
    assert len(unique) == 2, f"Expected 2 unique, got {len(unique)}"
    assert len(duplicates) == 1, f"Expected 1 duplicate, got {len(duplicates)}"
    assert report["deduplication_report"]["statistics"]["level_5_doi_missing_title_journal_year_duplicates"] == 1
    print("✓ test_author_year_journal_dedup passed")


def test_potential_duplicate_flagging():
    """Test that matches below confirmed but above potential thresholds get flagged."""
    dedup = Deduplicator()

    # Title similarity ~0.88 — below L3 (0.94) and L4 (0.90) confirmed,
    # but above L3 potential (0.80) and L4 potential (0.75)
    records = [
        make_record(
            "A Study of Design Thinking Methods in Engineering Education Contexts",
            authors="Anderson, M.", year=2024, journal="Design Journal"
        ),
        make_record(
            "Examining Design Thinking Methods in Engineering Education Contexts",
            authors="Anderson, M.", year=2024, journal="Design Journal"
        ),
    ]

    unique, duplicates, report = dedup.deduplicate(records)

    # Title sim ~0.82 — below L4 confirmed (0.90) but above L4 potential (0.75)
    # Same first author + same year → L4 potential flag
    assert len(unique) == 2, f"Expected 2 unique (potential only), got {len(unique)}"
    assert len(duplicates) == 0, f"Expected 0 confirmed duplicates, got {len(duplicates)}"
    assert report["deduplication_report"]["statistics"]["potential_duplicates_flagged"] >= 1
    assert len(dedup.potential_duplicates) == 1
    print("✓ test_potential_duplicate_flagging passed")


def test_duplicate_group_tracking():
    """Test records receive duplicate_group_id and primary_record_id."""
    dedup = Deduplicator()

    records = [
        make_record("Paper A", doi="10.1234/test.1", authors="Smith, J.", year=2024),
        make_record("Paper A Dup", doi="10.1234/test.1", authors="Smith, J.", year=2024),
        make_record("Paper B", doi="10.1234/test.2", authors="Jones, M.", year=2024),
    ]

    unique, duplicates, report = dedup.deduplicate(records)

    # All records should have group tracking fields
    for r in unique + duplicates:
        assert "duplicate_group_id" in r, "Missing duplicate_group_id"
        assert r["duplicate_group_id"], f"Empty duplicate_group_id for {r.get('title')}"
        assert "primary_record_id" in r, "Missing primary_record_id"
        assert "dedup_level" in r, "Missing dedup_level"
        assert "dedup_reason" in r, "Missing dedup_reason"
        assert "source_databases_merged" in r, "Missing source_databases_merged"
        assert "fields_merged" in r, "Missing fields_merged"
        assert "potential_duplicate_group_id" in r, "Missing potential_duplicate_group_id"
        assert "potential_duplicate_of" in r, "Missing potential_duplicate_of"

    # The two records with same DOI should be in same group
    group_ids = set(r["duplicate_group_id"] for r in unique + duplicates)
    assert len(group_ids) == 2, f"Expected 2 groups, got {len(group_ids)}"

    # Duplicates should have dedup_level > 0
    for d in duplicates:
        assert d["dedup_level"] > 0, f"Duplicate should have dedup_level > 0"
        assert d["dedup_reason"], f"Duplicate should have dedup_reason"
    # Unique records should have dedup_level == 0
    for u in unique:
        assert u["dedup_level"] == 0, f"Unique should have dedup_level == 0"

    print("✓ test_duplicate_group_tracking passed")


def test_cross_source_overlap():
    """Test cross-source overlap analysis between OpenAlex and Crossref."""
    dedup = Deduplicator()

    records = [
        make_record("Paper A", doi="10.1234/shared.1", source="OpenAlex"),
        make_record("Paper A Crossref", doi="10.1234/shared.1", source="Crossref"),
        make_record("Paper B Crossref", doi="10.1234/only.cr.1", source="Crossref"),
    ]

    unique, duplicates, report = dedup.deduplicate(records)

    overlap = report["deduplication_report"].get("cross_source_overlap", {})
    assert overlap, "Cross-source overlap data missing from report"
    assert overlap.get("multi_source_groups", 0) >= 1, "Should have at least 1 multi-source group"
    assert "OpenAlex" in overlap.get("source_counts", {})
    assert "Crossref" in overlap.get("source_counts", {})
    print("✓ test_cross_source_overlap passed")


def test_clean_records():
    """Test record cleaning."""
    dedup = Deduplicator()

    records = [
        make_record("Valid Paper", year="2024"),
        make_record("", year="2023"),  # empty title
        make_record("Bad Year Paper", year="abcd"),
        make_record("Future Paper", year="2050"),
    ]

    cleaned = dedup.clean_records(records)
    assert len(cleaned) <= 3, f"Expected at most 3 records, got {len(cleaned)}"

    for r in cleaned:
        if r.get("title") == "Future Paper":
            assert r["year"] is None
    print("✓ test_clean_records passed")


def test_empty_input():
    """Test deduplication with empty input."""
    dedup = Deduplicator()
    unique, duplicates, report = dedup.deduplicate([])
    assert len(unique) == 0
    assert len(duplicates) == 0
    print("✓ test_empty_input passed")


def test_fields_merged():
    """Test that missing fields in primary are filled from duplicate."""
    dedup = Deduplicator()

    records = [
        make_record("Paper A", doi="10.1234/test.1", authors="Smith, J.", year=2024),
        make_record("Paper A Dup", doi="10.1234/test.1", authors="Smith, J.", year=2024),
    ]
    records[0]["abstract"] = ""
    records[1]["abstract"] = "This is a detailed abstract from the duplicate record."

    unique, duplicates, report = dedup.deduplicate(records)

    assert len(unique) == 1
    assert unique[0]["abstract"] == "This is a detailed abstract from the duplicate record."
    assert "abstract" in unique[0].get("fields_merged", "")
    print("✓ test_fields_merged passed")


def test_threshold_version():
    """Test that v0.3.2 conservative thresholds are set correctly."""
    dedup = Deduplicator()
    assert dedup.CONFIRMED_THRESHOLD_L3 == 0.94
    assert dedup.CONFIRMED_THRESHOLD_L4 == 0.90
    assert dedup.CONFIRMED_THRESHOLD_L5 == 0.88
    assert dedup.POTENTIAL_THRESHOLD_TITLE_YEAR == 0.80
    assert dedup.POTENTIAL_THRESHOLD_TITLE_AUTHOR == 0.75
    assert dedup.POTENTIAL_THRESHOLD_TITLE_JOURNAL == 0.75
    print("✓ test_threshold_version passed")


if __name__ == "__main__":
    print("Running deduplicator tests (v0.3.2)...\n")
    test_doi_dedup()
    test_doi_normalization_variants()
    test_title_dedup()
    test_title_similarity_year_dedup()
    test_title_author_year_dedup()
    test_fuzzy_title_dedup()
    test_author_year_journal_dedup()
    test_potential_duplicate_flagging()
    test_duplicate_group_tracking()
    test_cross_source_overlap()
    test_clean_records()
    test_empty_input()
    test_fields_merged()
    test_threshold_version()
    print("\nAll deduplicator tests passed!")
