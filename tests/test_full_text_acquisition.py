"""
Tests for full-text acquisition manager (v0.4.5).

Covers:
  1. Cascade logic — each source returns correct status
  2. Classification — acquisition_status from API results
  3. Reading mode derivation from acquisition status
  4. Evidence use level derivation
"""

import sys
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.full_text_acquisition_manager import FullTextAcquisitionManager


def make_record(title="Test Paper", doi="10.1234/test", abstract="A" * 100,
                citation_count=10, ai_reading_priority="priority_2_supporting"):
    return {
        "title": title,
        "doi": doi,
        "abstract": abstract,
        "citation_count": citation_count,
        "ai_reading_priority": ai_reading_priority,
        "journal": "Test Journal",
        "year": "2025",
    }


class TestAcquisitionCascade:
    """Test cascade logic with mocked API responses."""

    def test_unpaywall_first_in_cascade(self):
        """Unpaywall is the first source in cascade."""
        manager = FullTextAcquisitionManager(Path("/tmp/test"), unpaywall_email="test@test.com")
        with patch.object(manager, "_query_unpaywall") as mock_uw:
            mock_uw.return_value = {
                "is_oa": True,
                "pdf_url": "https://example.com/test.pdf",
                "landing_page_url": "https://example.com/landing",
                "host_type": "repository",
                "license": "cc-by",
            }
            result = manager._run_cascade("10.1234/test", "Test Paper")
            assert result["status"] == "full_text_url_available"
            assert result["source"] == "unpaywall"
            assert result["pdf_url"] == "https://example.com/test.pdf"

    def test_core_falls_back_after_unpaywall(self):
        """CORE is queried when Unpaywall returns closed."""
        manager = FullTextAcquisitionManager(Path("/tmp/test"), unpaywall_email="test@test.com")
        with patch.object(manager, "_query_unpaywall") as mock_uw, \
             patch.object(manager, "_query_core") as mock_core:
            mock_uw.return_value = {"is_oa": False}
            mock_core.return_value = {
                "full_text_available": True,
                "pdf_url": "https://core.ac.uk/test.pdf",
                "landing_page_url": "",
            }
            result = manager._run_cascade("10.1234/test", "Test Paper")
            assert result["status"] == "full_text_url_available"
            assert result["source"] == "core"

    def test_openalex_falls_back_after_unpaywall_and_core(self):
        """OpenAlex is queried as third source."""
        manager = FullTextAcquisitionManager(Path("/tmp/test"), unpaywall_email="test@test.com")
        with patch.object(manager, "_query_unpaywall") as mock_uw, \
             patch.object(manager, "_query_core") as mock_core, \
             patch.object(manager, "_query_openalex") as mock_oa:
            mock_uw.return_value = {"is_oa": False}
            mock_core.return_value = {"full_text_available": False}
            mock_oa.return_value = {
                "is_oa": True,
                "pdf_url": "https://openalex.org/test.pdf",
                "landing_page_url": "",
            }
            result = manager._run_cascade("10.1234/test", "Test Paper")
            assert result["status"] == "full_text_url_available"
            assert result["source"] == "openalex"

    def test_all_sources_fail_returns_metadata_only(self):
        """When all sources fail, result is metadata_only."""
        manager = FullTextAcquisitionManager(Path("/tmp/test"), unpaywall_email="test@test.com")
        with patch.object(manager, "_query_unpaywall") as mock_uw, \
             patch.object(manager, "_query_core") as mock_core, \
             patch.object(manager, "_query_openalex") as mock_oa, \
             patch.object(manager, "_query_semantic_scholar") as mock_ss, \
             patch.object(manager, "_query_crossref") as mock_cr, \
             patch.object(manager, "_check_publisher_landing") as mock_pub:
            mock_uw.return_value = {"is_oa": False}
            mock_core.return_value = {"full_text_available": False}
            mock_oa.return_value = {"is_oa": False}
            mock_ss.return_value = {"is_oa": False}
            mock_cr.return_value = {"is_oa": False}
            mock_pub.return_value = {"is_oa": False}
            result = manager._run_cascade("10.1234/test", "Test Paper")
            assert result["status"] == "metadata_only"
            assert result["source"] == "none"

    def test_no_unpaywall_email_skips_unpaywall(self):
        """Without Unpaywall email, cascade starts at CORE."""
        manager = FullTextAcquisitionManager(Path("/tmp/test"), unpaywall_email=None)
        with patch.object(manager, "_query_core") as mock_core:
            mock_core.return_value = {
                "full_text_available": True,
                "pdf_url": "https://core.ac.uk/test.pdf",
                "landing_page_url": "",
            }
            result = manager._run_cascade("10.1234/test", "Test Paper")
            assert result["status"] == "full_text_url_available"
            assert result["source"] == "core"


class TestClassification:
    """Test acquisition status classification."""

    def test_reading_level_full_text(self):
        """full_text_url_available → full_text reading level."""
        manager = FullTextAcquisitionManager(Path("/tmp/test"))
        record = make_record()
        record["full_text_acquisition_status"] = "full_text_url_available"
        level = manager._determine_reading_level(record)
        assert level == "full_text"

    def test_reading_level_full_text_downloaded(self):
        """full_text_downloaded → full_text reading level."""
        manager = FullTextAcquisitionManager(Path("/tmp/test"))
        record = make_record()
        record["full_text_acquisition_status"] = "full_text_downloaded"
        level = manager._determine_reading_level(record)
        assert level == "full_text"

    def test_reading_level_abstract_only_with_abstract(self):
        """With abstract available but no full text → abstract_only."""
        manager = FullTextAcquisitionManager(Path("/tmp/test"))
        record = make_record(abstract="A" * 100)
        record["full_text_acquisition_status"] = "metadata_only"
        level = manager._determine_reading_level(record)
        assert level == "abstract_only"

    def test_reading_level_metadata_only_no_abstract(self):
        """No abstract and no full text → metadata_only."""
        manager = FullTextAcquisitionManager(Path("/tmp/test"))
        record = make_record(abstract="")
        record["full_text_acquisition_status"] = "metadata_only"
        level = manager._determine_reading_level(record)
        assert level == "metadata_only"

    def test_reading_level_metadata_only_short_abstract(self):
        """Abstract < 50 chars → metadata_only."""
        manager = FullTextAcquisitionManager(Path("/tmp/test"))
        record = make_record(abstract="Short")
        record["full_text_acquisition_status"] = "metadata_only"
        level = manager._determine_reading_level(record)
        assert level == "metadata_only"

    def test_no_doi_marks_metadata_only(self):
        """Records without DOI are immediately classified as metadata_only."""
        manager = FullTextAcquisitionManager(Path("/tmp/test"))
        records = [make_record(doi="", abstract="")]
        result = manager.run_full_acquisition(records)
        assert result[0]["full_text_acquisition_status"] == "metadata_only"
        assert result[0]["full_text_source"] == "none"
        assert result[0]["ai_reading_level"] == "metadata_only"


class TestEvidenceUseLevel:
    """Test evidence use level derivation from literature_card_builder."""

    def test_core_evidence_from_full_text_priority_1(self):
        from src.literature_card_builder import LiteratureCardBuilder
        builder = LiteratureCardBuilder()
        record = make_record(ai_reading_priority="priority_1_core")
        level = builder._derive_evidence_use_level(record, "full_text")
        assert level == "core_evidence"

    def test_supporting_evidence_from_full_text_priority_2(self):
        from src.literature_card_builder import LiteratureCardBuilder
        builder = LiteratureCardBuilder()
        record = make_record(ai_reading_priority="priority_2_supporting")
        level = builder._derive_evidence_use_level(record, "full_text")
        assert level == "supporting_evidence"

    def test_trend_only_from_abstract_only_priority_3(self):
        from src.literature_card_builder import LiteratureCardBuilder
        builder = LiteratureCardBuilder()
        record = make_record(ai_reading_priority="priority_3_manual_check")
        level = builder._derive_evidence_use_level(record, "abstract_only")
        assert level == "trend_only"

    def test_metadata_only_from_metadata_priority_3(self):
        from src.literature_card_builder import LiteratureCardBuilder
        builder = LiteratureCardBuilder()
        record = make_record(ai_reading_priority="priority_3_manual_check")
        level = builder._derive_evidence_use_level(record, "metadata_only")
        assert level == "metadata_only"

    def test_not_for_claims_from_excluded(self):
        from src.literature_card_builder import LiteratureCardBuilder
        builder = LiteratureCardBuilder()
        record = make_record()
        record["full_text_acquisition_status"] = "excluded_due_to_no_evidence"
        level = builder._derive_evidence_use_level(record, "metadata_only")
        assert level == "not_for_claims"


class TestAcquisitionReport:
    """Test report generation."""

    def test_report_dataframe_has_expected_rows(self):
        manager = FullTextAcquisitionManager(Path("/tmp/test"))
        manager.stats["total"] = 50
        manager.stats["full_text_url_available"] = 20
        manager.stats["by_source"]["unpaywall"] = 10
        manager.stats["by_source"]["core"] = 5
        df = manager.build_acquisition_report()
        assert len(df) >= 10  # Multiple metric rows
        assert "指标" in df.columns
        assert "值" in df.columns


class TestRunFullAcquisition:
    """Integration-style tests for run_full_acquisition."""

    def test_run_full_acquisition_updates_all_records(self):
        manager = FullTextAcquisitionManager(Path("/tmp/test"))
        records = [
            make_record(doi=f"10.test/paper{i}", title=f"Paper {i}")
            for i in range(3)
        ]
        for r in records:
            r["full_text_acquisition_status"] = r.get("full_text_acquisition_status", "unchecked")

        with patch.object(manager, "_run_cascade") as mock_cascade:
            mock_cascade.return_value = {
                "status": "full_text_url_available",
                "source": "unpaywall",
                "pdf_url": "https://example.com/test.pdf",
                "landing_page_url": "",
            }
            result = manager.run_full_acquisition(records)

        assert len(result) == 3
        assert manager.stats["total"] == 3
        assert manager.stats["full_text_url_available"] == 3
        for r in result:
            assert r["full_text_acquisition_status"] == "full_text_url_available"
            assert r["full_text_source"] == "unpaywall"
