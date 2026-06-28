"""Tests for year filtering (v0.3.3).

Tests:
  - Year filter removes out-of-range records
  - out_of_range_records.xlsx generated
  - Year filter validation in data audit
"""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.data_quality_auditor import DataQualityAuditor


def make_record(title="Test", year=2024):
    """Create a minimal test record for filtering."""
    return {
        "title": title,
        "authors": "Smith, J.",
        "year": year,
        "journal": "Test Journal",
        "abstract": "Test abstract with enough characters for quality checks.",
        "keywords": "test",
        "doi": "10.1234/test.1",
        "url": "",
        "source_database": "OpenAlex",
        "citation_count": 10,
        "open_access_status": "unknown",
        "pdf_url": "",
        "document_type": "Journal Article",
        "language": "en",
        "data_mode": "REAL",
        "verification_status": "verified_basic",
        "Relevance_Level": "high",
    }


# ── Filter Tests ──────────────────────────────────────────────────────

def test_year_filter_removes_pre_start():
    """Records before start year are filtered out."""
    records = [
        make_record("Paper 2019", year=2019),
        make_record("Paper 2020", year=2020),
        make_record("Paper 2022", year=2022),
    ]

    from src.main import DesignReviewWorkflow
    with tempfile.TemporaryDirectory() as tmpdir:
        in_range, out_of_range = DesignReviewWorkflow._filter_by_year(
            records, {"start": 2020, "end": 2025}, Path(tmpdir)
        )

        assert len(in_range) == 2, f"Expected 2 in range, got {len(in_range)}"
        assert len(out_of_range) == 1, f"Expected 1 out of range, got {len(out_of_range)}"
        assert out_of_range[0]["year"] == 2019
    print("✓ test_year_filter_removes_pre_start passed")


def test_year_filter_removes_post_end():
    """Records after end year are filtered out."""
    records = [
        make_record("Paper 2024", year=2024),
        make_record("Paper 2026", year=2026),
        make_record("Paper 2027", year=2027),
    ]

    from src.main import DesignReviewWorkflow
    with tempfile.TemporaryDirectory() as tmpdir:
        in_range, out_of_range = DesignReviewWorkflow._filter_by_year(
            records, {"start": 2020, "end": 2025}, Path(tmpdir)
        )

        assert len(in_range) == 1, f"Expected 1 in range, got {len(in_range)}"
        assert len(out_of_range) == 2, f"Expected 2 out of range, got {len(out_of_range)}"
        # 2026 and 2027 should both be filtered
        out_years = {r["year"] for r in out_of_range}
        assert 2026 in out_years
        assert 2027 in out_years
    print("✓ test_year_filter_removes_post_end passed")


def test_year_filter_keeps_null_year():
    """Records with null/missing year are kept (can't judge)."""
    records = [
        make_record("Paper A", year=None),
        make_record("Paper B", year=2022),
    ]

    from src.main import DesignReviewWorkflow
    with tempfile.TemporaryDirectory() as tmpdir:
        in_range, out_of_range = DesignReviewWorkflow._filter_by_year(
            records, {"start": 2020, "end": 2025}, Path(tmpdir)
        )

        assert len(in_range) == 2, f"Null-year records should be kept, got {len(in_range)}"
        assert len(out_of_range) == 0
    print("✓ test_year_filter_keeps_null_year passed")


def test_year_filter_generates_out_of_range_xlsx():
    """out_of_range_records.xlsx is generated when records are filtered."""
    records = [
        make_record("Paper 2014", year=2014),
        make_record("Paper 2015", year=2015),
        make_record("Paper 2026", year=2026),
    ]

    from src.main import DesignReviewWorkflow
    with tempfile.TemporaryDirectory() as tmpdir:
        in_range, out_of_range = DesignReviewWorkflow._filter_by_year(
            records, {"start": 2015, "end": 2025}, Path(tmpdir)
        )

        assert len(in_range) == 1, f"Expected 1 in range, got {len(in_range)}"
        assert len(out_of_range) == 2

        # Check file was created
        oor_file = Path(tmpdir) / "03_metadata_cleaned" / "out_of_range_records.xlsx"
        assert oor_file.exists(), f"out_of_range_records.xlsx not found at {oor_file}"

        import pandas as pd
        df = pd.read_excel(oor_file)
        assert len(df) == 2, f"Expected 2 rows in OOR file, got {len(df)}"
    print("✓ test_year_filter_generates_out_of_range_xlsx passed")


def test_year_filter_no_time_range_passes_all():
    """If no time_range specified, all records pass."""
    records = [
        make_record("Paper 2000", year=2000),
        make_record("Paper 2030", year=2030),
    ]

    from src.main import DesignReviewWorkflow
    with tempfile.TemporaryDirectory() as tmpdir:
        in_range, out_of_range = DesignReviewWorkflow._filter_by_year(
            records, {}, Path(tmpdir)
        )

        assert len(in_range) == 2, "All records should pass when no range specified"
        assert len(out_of_range) == 0
    print("✓ test_year_filter_no_time_range_passes_all passed")


# ── Audit Year Validation Tests ───────────────────────────────────────

def test_year_validation_pass():
    """When actual year range within requested range → PASS."""
    auditor = DataQualityAuditor()

    year_stats = {"min": 2020, "max": 2024, "missing": 0, "out_of_range": 0}
    filter_config = {
        "requested_start": 2015,
        "requested_end": 2026,
        "out_of_range_count": 0,
        "out_of_range_file": "out_of_range_records.xlsx",
    }

    result = auditor._validate_year_range(year_stats, filter_config)
    assert result["year_filter_status"] == "PASS", \
        f"Expected PASS, got {result['year_filter_status']}"
    assert result["requested_year_range"] == "2015 – 2026"
    assert result["actual_year_range"] == "2020 – 2024"
    assert result["out_of_range_records_count"] == 0
    print("✓ test_year_validation_pass passed")


def test_year_validation_fail_pre_start():
    """Actual min before requested start → FAIL."""
    auditor = DataQualityAuditor()

    year_stats = {"min": 2002, "max": 2026, "missing": 0, "out_of_range": 0}
    filter_config = {
        "requested_start": 2015,
        "requested_end": 2026,
        "out_of_range_count": 10,
        "out_of_range_file": "out_of_range_records.xlsx",
    }

    result = auditor._validate_year_range(year_stats, filter_config)
    assert result["year_filter_status"] == "FAIL", \
        f"Expected FAIL, got {result['year_filter_status']}"
    assert len(result["year_filter_issues"]) >= 2
    print("✓ test_year_validation_fail_pre_start passed")


def test_year_validation_fail_out_of_range_count():
    """Non-zero out_of_range_count → FAIL."""
    auditor = DataQualityAuditor()

    year_stats = {"min": 2015, "max": 2026, "missing": 0, "out_of_range": 0}
    filter_config = {
        "requested_start": 2015,
        "requested_end": 2026,
        "out_of_range_count": 3,
        "out_of_range_file": "out_of_range_records.xlsx",
    }

    result = auditor._validate_year_range(year_stats, filter_config)
    assert result["year_filter_status"] == "FAIL", \
        f"Expected FAIL for out_of_range_count=3, got {result['year_filter_status']}"
    print("✓ test_year_validation_fail_out_of_range_count passed")


def test_year_validation_not_configured():
    """No config → NOT_CONFIGURED."""
    auditor = DataQualityAuditor()

    result = auditor._validate_year_range(
        {"min": 2020, "max": 2024, "missing": 0, "out_of_range": 0}
    )
    assert result["year_filter_status"] == "NOT_CONFIGURED"
    print("✓ test_year_validation_not_configured passed")


# ── Integration: Candidate Pool with Year Limits ──────────────────────

def test_candidate_pool_respects_year_range():
    """Verify that year-filtered records don't enter candidate pools."""
    from src.candidate_pool_builder import CandidatePoolBuilder

    builder = CandidatePoolBuilder()

    # Simulate what happens after year filter: only 2015+ records remain
    records = [
        make_record("In Range 2017", year=2017),
        make_record("In Range 2022", year=2022),
    ]
    # Add relevance fields
    for r in records:
        r["Relevance_Level"] = "high"
        r["Relevance_Score"] = 8
        r["Initial_Screening_Decision"] = "include_candidate"
        r["data_mode"] = "REAL"
        r["dedup_level"] = 0

    pools = builder.build_pools(records)

    assert len(pools["final"]) == 2, f"Expected 2 final, got {len(pools['final'])}"
    assert len(pools["ai_reading"]) == 2
    assert len(pools["excluded"]) == 0
    print("✓ test_candidate_pool_respects_year_range passed")


if __name__ == "__main__":
    print("Running year filtering tests (v0.3.3)...\n")
    test_year_filter_removes_pre_start()
    test_year_filter_removes_post_end()
    test_year_filter_keeps_null_year()
    test_year_filter_generates_out_of_range_xlsx()
    test_year_filter_no_time_range_passes_all()
    test_year_validation_pass()
    test_year_validation_fail_pre_start()
    test_year_validation_fail_out_of_range_count()
    test_year_validation_not_configured()
    test_candidate_pool_respects_year_range()
    print("\nAll year filtering tests passed! (10 tests)")
