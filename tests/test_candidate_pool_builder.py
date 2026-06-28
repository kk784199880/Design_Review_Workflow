"""Tests for candidate pool builder module (v0.3.3).

v0.3.3 changes:
  - final_pool includes high AND medium relevance
  - ai_reading is a SUBSET of final_pool
  - DOI and abstract are scoring bonuses, not hard requirements
  - OA status and verification_status not required for final pool
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.candidate_pool_builder import CandidatePoolBuilder, _get_field


def make_record(title="Test Paper", relevance="high", oa="unknown",
                verif="verified_basic", citation=10, data_mode="REAL",
                abstract="Test abstract with enough length for quality scoring tests.",
                doi="10.1234/test.1", year=2024, journal="Test Journal",
                doc_type="Journal Article"):
    """Helper to create a standardized test record."""
    return {
        "title": title,
        "authors": "Smith, J.",
        "year": year,
        "journal": journal,
        "abstract": abstract,
        "keywords": "test",
        "doi": doi,
        "url": "",
        "source_database": "OpenAlex",
        "citation_count": citation,
        "open_access_status": oa,
        "pdf_url": "",
        "document_type": doc_type,
        "language": "en",
        "retrieved_at": "2024-01-01",
        "data_mode": data_mode,
        "retrieval_status": "OK",
        "source_url": "",
        "Relevance_Level": relevance,
        "Relevance_Score": 8 if relevance == "high" else (5 if relevance == "medium" else 1),
        "Initial_Screening_Decision": "exclude_candidate" if relevance == "exclude_candidate"
            else "include_candidate" if relevance in ("high", "medium") else "maybe",
        "verification_status": verif,
        "Review_Theme": "Design_Education",
        "Research_Method": "Mixed_Methods",
        "Classification_Confidence": "HIGH",
        "dedup_level": 0,
    }


# ── Required Tests ────────────────────────────────────────────────────

def test_high_relevance_enters_final():
    """high relevance + REAL + title/year/journal → final_candidate_pool."""
    builder = CandidatePoolBuilder()

    records = [
        make_record("High Quality Paper", relevance="high", year=2024,
                    journal="Design Studies", data_mode="REAL"),
    ]

    pools = builder.build_pools(records)

    assert len(pools["final"]) == 1, f"Expected 1 final, got {len(pools['final'])}"
    assert pools["final"][0]["pool"] == "final"
    assert pools["final"][0]["pool_reason"].startswith("Final candidate")
    # AI reading is subset of final (1 record, under 50 cap)
    assert len(pools["ai_reading"]) == 1
    print("✓ test_high_relevance_enters_final passed")


def test_medium_relevance_enters_final():
    """medium relevance + REAL + title/year/venue → final_candidate_pool."""
    builder = CandidatePoolBuilder()

    records = [
        make_record("Medium Paper With Venue", relevance="medium", year=2023,
                    journal="", data_mode="REAL"),
    ]
    # Add venue field to simulate venue-based record
    records[0]["venue"] = "Design Conference Proceedings"

    pools = builder.build_pools(records)

    assert len(pools["final"]) == 1, f"Expected 1 final (venue-based), got {len(pools['final'])}"
    # Verify it's in final not excluded
    assert pools["final"][0]["pool"] == "final"
    print("✓ test_medium_relevance_enters_final passed")


def test_exclude_candidate_not_in_final():
    """exclude_candidate → NOT final_candidate_pool."""
    builder = CandidatePoolBuilder()

    records = [
        make_record("Excluded By Rule", relevance="exclude_candidate", year=2024,
                    journal="Design Studies", data_mode="REAL"),
    ]

    pools = builder.build_pools(records)

    assert len(pools["final"]) == 0, f"Expected 0 final, got {len(pools['final'])}"
    assert len(pools["excluded"]) == 1
    assert "exclude_candidate" in pools["excluded"][0]["pool_reason"]
    print("✓ test_exclude_candidate_not_in_final passed")


def test_sample_data_not_in_final():
    """sample data → NOT final_candidate_pool."""
    builder = CandidatePoolBuilder()

    records = [
        make_record("Sample Paper", relevance="high", year=2024,
                    journal="Design Studies", data_mode="SAMPLE"),
    ]

    pools = builder.build_pools(records)

    assert len(pools["final"]) == 0, f"Expected 0 final for sample data, got {len(pools['final'])}"
    assert len(pools["excluded"]) == 1
    assert "Sample" in pools["excluded"][0]["pool_reason"]
    print("✓ test_sample_data_not_in_final passed")


def test_final_zero_implies_ai_zero():
    """final_candidate_pool = 0 → ai_reading_pool = 0."""
    builder = CandidatePoolBuilder()

    # All records excluded by relevance
    records = [
        make_record(f"Excluded {i}", relevance="exclude_candidate",
                    data_mode="REAL")
        for i in range(5)
    ]

    pools = builder.build_pools(records)

    assert len(pools["final"]) == 0
    assert len(pools["ai_reading"]) == 0, \
        f"AI reading should be 0 when final is 0, got {len(pools['ai_reading'])}"
    assert builder.stats["final_pool"] == 0
    assert builder.stats["ai_reading_total"] == 0
    print("✓ test_final_zero_implies_ai_zero passed")


def test_ai_reading_is_subset_of_final():
    """ai_reading_pool MUST be a subset of final_candidate_pool."""
    builder = CandidatePoolBuilder()

    # Create 60 high-relevance REAL records with full metadata
    records = []
    for i in range(60):
        records.append(make_record(
            f"Paper {i:03d}", relevance="high", year=2024,
            journal="Design Studies", data_mode="REAL",
            citation=i, doi=f"10.1234/test.{i}",
        ))

    pools = builder.build_pools(records)

    # All 60 are final pool (high+REAL+title+year+journal)
    assert len(pools["final"]) == 60, f"Expected 60 final, got {len(pools['final'])}"
    # AI reading capped at 50
    assert len(pools["ai_reading"]) == 50, f"Expected 50 AI reading, got {len(pools['ai_reading'])}"

    # Verify AI reading is subset of final pool
    ai_ids = {id(r) for r in pools["ai_reading"]}
    final_ids = {id(r) for r in pools["final"]}
    assert ai_ids.issubset(final_ids), \
        f"AI reading is NOT a subset of final! Extra records: {len(ai_ids - final_ids)}"

    # The 10 overflow records go to manual review
    assert len(pools["manual_review"]) == 10, \
        f"Expected 10 manual review (overflow), got {len(pools['manual_review'])}"

    print("✓ test_ai_reading_is_subset_of_final passed")


# ── Additional Tests ──────────────────────────────────────────────────

def test_medium_without_journal_goes_to_manual():
    """medium relevance without journal/venue → manual review, not final."""
    builder = CandidatePoolBuilder()

    records = [
        make_record("Medium No Journal", relevance="medium", year=2024,
                    journal="", data_mode="REAL"),
    ]

    pools = builder.build_pools(records)

    assert len(pools["final"]) == 0, f"Expected 0 final (no journal), got {len(pools['final'])}"
    assert len(pools["manual_review"]) == 1
    print("✓ test_medium_without_journal_goes_to_manual passed")


def test_confirmed_duplicate_to_excluded():
    """Confirmed duplicates go to excluded, not final."""
    builder = CandidatePoolBuilder()

    r = make_record("Dup Paper", relevance="high", year=2024,
                    journal="Design Studies", data_mode="REAL")
    r["dedup_level"] = 1  # Confirmed duplicate

    pools = builder.build_pools([r])

    assert len(pools["final"]) == 0
    assert len(pools["excluded"]) == 1
    assert "duplicate" in pools["excluded"][0]["pool_reason"].lower()
    print("✓ test_confirmed_duplicate_to_excluded passed")


def test_editorial_doc_type_to_excluded():
    """Editorial/correction/book-review doc types go to excluded."""
    builder = CandidatePoolBuilder()

    excluded_types = ["editorial", "correction", "book review", "book-review", "erratum"]
    records = []
    for dt in excluded_types:
        r = make_record(f"{dt.title()} Paper", relevance="high", year=2024,
                        journal="Test Journal", data_mode="REAL", doc_type=dt)
        records.append(r)

    pools = builder.build_pools(records)

    assert len(pools["final"]) == 0, f"Expected 0 final for excluded doc types, got {len(pools['final'])}"
    assert len(pools["excluded"]) == len(excluded_types), \
        f"Expected {len(excluded_types)} excluded, got {len(pools['excluded'])}"
    for r in pools["excluded"]:
        assert "document type" in r["pool_reason"].lower()
    print("✓ test_editorial_doc_type_to_excluded passed")


def test_sample_only_verification_to_excluded():
    """verification_status=sample_only → excluded pool."""
    builder = CandidatePoolBuilder()

    r = make_record("Sample Only", relevance="high", year=2024,
                    journal="Design Studies", data_mode="REAL", verif="sample_only")

    pools = builder.build_pools([r])

    assert len(pools["final"]) == 0
    assert len(pools["excluded"]) == 1
    assert "sample_only" in pools["excluded"][0]["pool_reason"].lower()
    print("✓ test_sample_only_verification_to_excluded passed")


def test_low_relevance_goes_to_manual():
    """low relevance records go to manual review (not final, not excluded)."""
    builder = CandidatePoolBuilder()

    records = [
        make_record("Low Paper", relevance="low", year=2024,
                    journal="Test Journal", data_mode="REAL"),
    ]

    pools = builder.build_pools(records)

    assert len(pools["final"]) == 0, f"Expected 0 final for low, got {len(pools['final'])}"
    assert len(pools["manual_review"]) == 1
    assert "relevance=low" in pools["manual_review"][0].get("pool_reason", "").lower()
    print("✓ test_low_relevance_goes_to_manual passed")


def test_field_name_normalization():
    """Test _get_field handles both capitalized and lowercase field names."""
    # Record with capitalized field names (as from literature matrix)
    r_cap = {
        "Relevance_Level": "high",
        "Title": "Test Paper",
        "Journal": "Design Studies",
        "data_mode": "REAL",
    }

    assert _get_field(r_cap, "relevance_level") == "high"
    assert _get_field(r_cap, "title") == "Test Paper"
    assert _get_field(r_cap, "journal") == "Design Studies"
    assert _get_field(r_cap, "data_mode") == "REAL"

    # Record with lowercase field names
    r_low = {
        "relevance_level": "medium",
        "title": "Another Paper",
        "journal": "Design Journal",
        "data_mode": "REAL",
    }

    assert _get_field(r_low, "relevance_level") == "medium"
    assert _get_field(r_low, "title") == "Another Paper"
    assert _get_field(r_low, "journal") == "Design Journal"

    print("✓ test_field_name_normalization passed")


def test_empty_title_to_excluded():
    """Empty title → excluded, even with high relevance."""
    builder = CandidatePoolBuilder()

    records = [
        make_record("", relevance="high", year=2024, journal="Test", data_mode="REAL"),
    ]

    pools = builder.build_pools(records)

    assert len(pools["final"]) == 0
    assert len(pools["excluded"]) == 1
    assert "title" in pools["excluded"][0]["pool_reason"].lower()
    print("✓ test_empty_title_to_excluded passed")


def test_missing_year_not_in_final():
    """Missing year → not in final pool."""
    builder = CandidatePoolBuilder()

    records = [
        make_record("No Year Paper", relevance="high", year=None,
                    journal="Design Studies", data_mode="REAL"),
    ]

    pools = builder.build_pools(records)

    assert len(pools["final"]) == 0, f"Expected 0 final for missing year, got {len(pools['final'])}"
    assert len(pools["manual_review"]) == 1
    print("✓ test_missing_year_not_in_final passed")


def test_quality_score_max():
    """Test maximum quality score (10)."""
    builder = CandidatePoolBuilder()

    r = make_record("Max Paper", relevance="high", year=2024, journal="Design Studies",
                    data_mode="REAL", citation=100,
                    abstract="A comprehensive study of design education with detailed "
                    "methodology and findings from multiple institutions across the country.",
                    doi="10.1234/max.1")
    r["pdf_url"] = "https://example.com/paper.pdf"

    score = builder._compute_quality_score(r)
    assert score == 10, f"Expected quality score 10, got {score}"
    print("✓ test_quality_score_max passed")


def test_quality_score_min():
    """Test minimum quality score (0)."""
    builder = CandidatePoolBuilder()

    r = make_record("", relevance="exclude_candidate", year=None, journal="",
                    data_mode="SAMPLE", citation=0, abstract="", doi="")
    r["open_access_status"] = "closed"

    score = builder._compute_quality_score(r)
    assert score == 0, f"Expected quality score 0, got {score}"
    print("✓ test_quality_score_min passed")


def test_backward_compat_priorities():
    """Test backward-compatible priority property aliases."""
    builder = CandidatePoolBuilder()
    assert builder.PRIORITY_1 == "priority_1_core"
    assert builder.PRIORITY_2 == "priority_2_supporting"
    assert builder.PRIORITY_3 == "priority_3_manual_check"
    print("✓ test_backward_compat_priorities passed")


def test_save_pools():
    """Test saving pools creates all Excel files + v0.4 manifest."""
    import tempfile

    builder = CandidatePoolBuilder()

    records = [
        make_record("Final 1", relevance="high", year=2024, journal="Design Studies",
                    data_mode="REAL", citation=15, doi="10.1234/f.1"),
        make_record("Final 2", relevance="medium", year=2023, journal="Design Journal",
                    data_mode="REAL", citation=5, doi="10.1234/f.2"),
        make_record("Excluded Dup", relevance="high", year=2024,
                    journal="Design Studies", data_mode="REAL"),
    ]
    records[2]["dedup_level"] = 1  # Confirmed duplicate

    builder.build_pools(records)

    with tempfile.TemporaryDirectory() as tmpdir:
        paths = builder.save_pools(Path(tmpdir))

        assert "final" in paths
        assert paths["final"].exists()
        assert "ai_reading" in paths
        assert paths["ai_reading"].exists()
        assert "manual_review" in paths
        assert paths["manual_review"].exists()
        assert "excluded" in paths
        assert paths["excluded"].exists()
        assert "summary" in paths
        assert paths["summary"].exists()

        # v0.4 manifest
        assert "v04_manifest" in paths
        assert paths["v04_manifest"].exists()
        manifest = paths["v04_manifest"].read_text(encoding="utf-8")
        assert "v0.4 AI Reading Input Manifest" in manifest
        assert "Priority 1 Core" in manifest
        assert "No-Sample-Data" in manifest

        # Summary should mention v0.3.3 and subset verification
        summary = paths["summary"].read_text(encoding="utf-8")
        assert "v0.3.3" in summary
        assert "Subset Verification" in summary
        assert "Final Candidates" in summary

    print("✓ test_save_pools passed")


def test_empty_records():
    """Test pool builder with empty input."""
    builder = CandidatePoolBuilder()
    pools = builder.build_pools([])
    for pool_name in ["final", "ai_reading", "manual_review", "excluded"]:
        assert len(pools[pool_name]) == 0, f"Expected empty {pool_name}"
    print("✓ test_empty_records passed")


def test_pool_and_reason_fields():
    """Test all records receive pool and pool_reason fields."""
    builder = CandidatePoolBuilder()

    records = [
        make_record("Final", relevance="high", year=2024, journal="DS", data_mode="REAL"),
        make_record("Manual", relevance="low", year=2024, journal="DJ", data_mode="REAL"),
        make_record("Excluded", relevance="exclude_candidate", data_mode="REAL"),
    ]

    pools = builder.build_pools(records)

    # AI reading is subset of final, so deduplicate by id()
    all_records = pools["manual_review"] + pools["excluded"]
    seen_ids = {id(r) for r in all_records}
    for r in pools["final"]:
        if id(r) not in seen_ids:
            all_records.append(r)
            seen_ids.add(id(r))
    assert len(all_records) == 3

    for r in all_records:
        assert "pool" in r, f"Missing pool for {r.get('title', '?')}"
        assert "pool_reason" in r, f"Missing pool_reason for {r.get('title', '?')}"

    # AI reading records have priority and quality score
    for r in pools["ai_reading"]:
        assert "ai_reading_priority" in r
        assert "ai_reading_quality_score" in r

    print("✓ test_pool_and_reason_fields passed")


if __name__ == "__main__":
    print("Running candidate pool builder tests (v0.3.3)...\n")
    test_high_relevance_enters_final()
    test_medium_relevance_enters_final()
    test_exclude_candidate_not_in_final()
    test_sample_data_not_in_final()
    test_final_zero_implies_ai_zero()
    test_ai_reading_is_subset_of_final()
    test_medium_without_journal_goes_to_manual()
    test_confirmed_duplicate_to_excluded()
    test_editorial_doc_type_to_excluded()
    test_sample_only_verification_to_excluded()
    test_low_relevance_goes_to_manual()
    test_field_name_normalization()
    test_empty_title_to_excluded()
    test_missing_year_not_in_final()
    test_quality_score_max()
    test_quality_score_min()
    test_backward_compat_priorities()
    test_save_pools()
    test_empty_records()
    test_pool_and_reason_fields()
    print("\nAll candidate pool builder tests passed! (21 tests)")
