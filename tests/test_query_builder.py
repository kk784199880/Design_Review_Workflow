"""Tests for query_builder module."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.query_builder import QueryBuilder


def test_build_all_queries():
    """Test that queries are generated for all target databases."""
    qb = QueryBuilder()
    queries = qb.build_all_queries(
        topic="Generative AI in Design Education",
        time_range={"start": 2015, "end": 2026},
    )

    expected_dbs = [
        "OpenAlex",
        "Crossref",
        "Semantic_Scholar",
        "WoS",
        "Scopus",
        "Google_Scholar",
    ]

    for db in expected_dbs:
        assert db in queries, f"Missing query for {db}"
        assert len(queries[db]) > 0, f"Empty query for {db}"

    # Check that AI-related terms appear in OpenAlex query
    assert "generative" in queries["OpenAlex"].lower()

    # Check that design-related terms appear
    assert "design" in queries["OpenAlex"].lower()

    print("✓ test_build_all_queries passed")


def test_core_query_concepts():
    """Test that concept groups are correctly identified."""
    qb = QueryBuilder()
    concepts = qb._build_core_query("Generative AI in Design Education")

    # Should identify AI and Design/Education concepts
    assert len(concepts) >= 2, f"Expected at least 2 concept groups, got {len(concepts)}"
    print(f"  Detected concept groups: {list(concepts.keys())}")
    print("✓ test_core_query_concepts passed")


def test_wos_template():
    """Test that WoS query includes manual search instructions."""
    qb = QueryBuilder()
    queries = qb.build_all_queries("AI tools for design students")

    wos_query = queries["WoS"]
    assert "TS=" in wos_query
    assert "SSCI" in wos_query
    print("✓ test_wos_template passed")


def test_scopus_template():
    """Test that Scopus query includes TITLE-ABS-KEY syntax."""
    qb = QueryBuilder()
    queries = qb.build_all_queries("design pedagogy technology")

    scopus_query = queries["Scopus"]
    assert "TITLE-ABS-KEY" in scopus_query
    print("✓ test_scopus_template passed")


if __name__ == "__main__":
    print("Running query_builder tests...\n")
    test_build_all_queries()
    test_core_query_concepts()
    test_wos_template()
    test_scopus_template()
    print("\nAll query_builder tests passed!")
