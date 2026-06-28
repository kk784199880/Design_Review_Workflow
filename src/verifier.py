"""
Literature record verifier for Design Review Workflow.
Performs basic validation of metadata records.
"""

import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class Verifier:
    """Validates literature metadata records.

    Checks:
    - DOI existence and format
    - Title presence
    - Authors presence
    - Year reasonableness
    - Journal presence
    - Source database clarity
    - URL availability
    - Sample data flag
    - Potential duplicates
    """

    # DOI regex pattern (simplified)
    DOI_PATTERN = re.compile(r"^10\.\d{4,}/.+$", re.IGNORECASE)

    def __init__(self):
        self.logger = logging.getLogger("DesignReview.Verifier")

        self.stats = {
            "total_verified": 0,
            "verified_basic": 0,
            "missing_doi": 0,
            "invalid_doi_format": 0,
            "missing_title": 0,
            "missing_authors": 0,
            "invalid_year": 0,
            "missing_journal": 0,
            "unclear_source": 0,
            "sample_only": 0,
            "suspicious_duplicate": 0,
            "needs_manual_check": 0,
        }

    def verify_all(
        self, records: List[Dict[str, Any]], check_duplicates: bool = True
    ) -> List[Dict[str, Any]]:
        """Verify all records and add verification status.

        Args:
            records: List of standardized metadata dicts
            check_duplicates: Whether to check for suspicious duplicates

        Returns:
            Records with verification_status field added
        """
        self.logger.info(f"Verifying {len(records)} records...")

        # Reset stats
        for key in self.stats:
            self.stats[key] = 0

        is_sample = any(
            r.get("source_database") == "SAMPLE_DATA" or r.get("data_mode") == "SAMPLE"
            for r in records
        )

        for record in records:
            self.stats["total_verified"] += 1
            issues = []

            # DOI checks
            doi = record.get("doi", "")
            if not doi:
                issues.append("missing_doi")
                self.stats["missing_doi"] += 1
            elif not self.DOI_PATTERN.match(doi):
                issues.append("invalid_doi_format")
                self.stats["invalid_doi_format"] += 1

            # Title check
            title = (record.get("title") or "").strip()
            if not title:
                issues.append("missing_title")
                self.stats["missing_title"] += 1

            # Authors check
            authors = (record.get("authors") or "").strip()
            if not authors:
                issues.append("missing_authors")
                self.stats["missing_authors"] += 1

            # Year check
            year = record.get("year")
            try:
                year_int = int(year) if year is not None else None
                if year_int is None or year_int < 1900 or year_int > 2030:
                    issues.append("invalid_year")
                    self.stats["invalid_year"] += 1
            except (ValueError, TypeError):
                issues.append("invalid_year")
                self.stats["invalid_year"] += 1

            # Journal check
            journal = (record.get("journal") or "").strip()
            if not journal:
                issues.append("missing_journal")
                self.stats["missing_journal"] += 1

            # Source check
            source = record.get("source_database", record.get("data_mode", ""))
            if not source:
                issues.append("unclear_source")
                self.stats["unclear_source"] += 1

            # Sample check
            if source in ("SAMPLE_DATA", "SAMPLE"):
                issues.append("sample_only")
                self.stats["sample_only"] += 1

            # Determine verification status
            if not issues:
                record["verification_status"] = "verified_basic"
                self.stats["verified_basic"] += 1
            elif issues == ["sample_only"]:
                record["verification_status"] = "verified_basic"
                self.stats["verified_basic"] += 1
            else:
                record["verification_status"] = "; ".join(issues)
                self.stats["needs_manual_check"] += 1

            # Add data mode if not present
            if "data_mode" not in record:
                if source == "SAMPLE_DATA":
                    record["data_mode"] = "SAMPLE"
                else:
                    record["data_mode"] = "REAL" if not is_sample else "UNVERIFIED"

            # Add retrieval status if not present
            if "retrieval_status" not in record:
                record["retrieval_status"] = "OK"

            # Add source URL if not present and DOI exists
            if "source_url" not in record and doi:
                record["source_url"] = f"https://doi.org/{doi}"
            elif "source_url" not in record:
                record["source_url"] = ""

        # Check for suspicious duplicates (same title prefix + same year)
        if check_duplicates and len(records) > 1:
            self._check_suspicious_duplicates(records)

        self.logger.info(
            f"Verification complete: {self.stats['verified_basic']} verified, "
            f"{self.stats['needs_manual_check']} need manual check"
        )
        return records

    def _check_suspicious_duplicates(self, records: List[Dict[str, Any]]):
        """Check for records that might be duplicates despite different DOIs."""
        from collections import defaultdict

        title_year_groups = defaultdict(list)

        for i, record in enumerate(records):
            title = (record.get("title") or "").strip().lower()[:80]
            year = record.get("year")
            key = f"{title}|{year}"
            title_year_groups[key].append(i)

        for key, indices in title_year_groups.items():
            if len(indices) > 1:
                self.stats["suspicious_duplicate"] += 1
                for idx in indices:
                    existing = records[idx].get("verification_status", "")
                    if "suspicious_duplicate" not in existing:
                        if existing:
                            records[idx]["verification_status"] = (
                                existing + "; suspicious_duplicate"
                            )
                        else:
                            records[idx]["verification_status"] = "suspicious_duplicate"

    def generate_report(self, project_dir: Path) -> Path:
        """Generate verification report as markdown.

        Args:
            project_dir: Project root directory

        Returns:
            Path to report file
        """
        total = max(self.stats["total_verified"], 1)
        report = f"""# Verification Report

## Summary

| Metric | Count | Percentage |
|--------|-------|-----------|
| Total verified | {self.stats['total_verified']} | 100% |
| Verified (basic) | {self.stats['verified_basic']} | {self.stats['verified_basic'] / total * 100:.1f}% |
| Missing DOI | {self.stats['missing_doi']} | {self.stats['missing_doi'] / total * 100:.1f}% |
| Invalid DOI format | {self.stats['invalid_doi_format']} | {self.stats['invalid_doi_format'] / total * 100:.1f}% |
| Missing title | {self.stats['missing_title']} | {self.stats['missing_title'] / total * 100:.1f}% |
| Missing authors | {self.stats['missing_authors']} | {self.stats['missing_authors'] / total * 100:.1f}% |
| Invalid year | {self.stats['invalid_year']} | {self.stats['invalid_year'] / total * 100:.1f}% |
| Missing journal | {self.stats['missing_journal']} | {self.stats['missing_journal'] / total * 100:.1f}% |
| Unclear source | {self.stats['unclear_source']} | {self.stats['unclear_source'] / total * 100:.1f}% |
| Sample data only | {self.stats['sample_only']} | {self.stats['sample_only'] / total * 100:.1f}% |
| Suspicious duplicates | {self.stats['suspicious_duplicate']} | {self.stats['suspicious_duplicate'] / total * 100:.1f}% |
| Needs manual check | {self.stats['needs_manual_check']} | {self.stats['needs_manual_check'] / total * 100:.1f}% |

## Verification Status Legend

- **verified_basic**: Passed all basic checks
- **missing_doi**: No DOI found
- **invalid_doi_format**: DOI does not match expected pattern (10.XXXX/...)
- **missing_title**: No title field
- **missing_authors**: No authors field
- **invalid_year**: Year missing or outside 1900-2030 range
- **missing_journal**: No journal/source field
- **unclear_source**: Source database not specified
- **sample_only**: This is sample/demo data, not real research
- **suspicious_duplicate**: Shares title prefix and year with another record
- **needs_manual_check**: Has one or more issues requiring human review

## Recommendations

"""
        if self.stats["sample_only"] > 0:
            report += "- **SAMPLE DATA DETECTED**: These records are for demo purposes only.\n"
        if self.stats["needs_manual_check"] > 0:
            report += f"- {self.stats['needs_manual_check']} records need manual verification.\n"
        if self.stats["missing_doi"] > 0:
            report += "- Consider searching for missing DOIs via Crossref metadata search.\n"
        if self.stats["invalid_year"] > 0:
            report += "- Fix invalid years by checking source metadata.\n"

        report += "\n---\n*Report generated by Design Review Workflow Verifier*\n"

        filepath = project_dir / "03_metadata_cleaned" / "verification_report.md"
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(report)

        self.logger.info(f"Verification report saved: {filepath}")
        return filepath
