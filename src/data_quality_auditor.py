"""
Data Quality Auditor for Design Review Workflow v0.3.1.

Produces a comprehensive data quality audit report covering:
- Field completeness (per-field fill rate)
- Value validity (DOI format, year range, etc.)
- Language and document type distribution
- Year distribution analysis
- Suspicious pattern detection
- Cross-source comparison
"""

import logging
import math
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    import pandas as pd
except ImportError:
    pd = None

from .utils import normalize_doi


class DataQualityAuditor:
    """Audits metadata records and generates comprehensive quality reports."""

    # Standard fields expected in each record
    EXPECTED_FIELDS = [
        "title", "authors", "year", "journal", "abstract", "keywords",
        "doi", "url", "source_database", "citation_count",
        "open_access_status", "pdf_url", "document_type", "language",
    ]

    # Valid DOI prefix pattern
    DOI_PATTERN = re.compile(r"^10\.\d{4,}/.+$")

    def __init__(self):
        self.logger = logging.getLogger("DesignReview.DataQualityAuditor")
        self.stats: Dict[str, Any] = {}
        self.field_completeness: Dict[str, Dict[str, int]] = {}
        self.issues: List[Dict[str, Any]] = []
        self.per_record_issues: Dict[int, List[str]] = defaultdict(list)

    def audit(
        self,
        records: List[Dict[str, Any]],
        year_filter_config: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Run full data quality audit on records.

        Args:
            records: List of standardized metadata dicts
            year_filter_config: Optional dict with keys:
                - requested_start: int
                - requested_end: int
                - out_of_range_count: int
                - out_of_range_file: str (path)

        Returns:
            Audit report dict with all quality metrics
        """
        self.logger.info(f"Auditing {len(records)} records...")

        if not records:
            return self._empty_report()

        # 1. Field completeness
        self._audit_field_completeness(records)

        # 2. DOI quality
        doi_stats = self._audit_doi_quality(records)

        # 3. Year distribution
        year_stats = self._audit_year_distribution(records)

        # 4. Value validity checks
        validity_stats = self._audit_value_validity(records)

        # 5. Language distribution
        language_stats = self._audit_language_distribution(records)

        # 6. Document type distribution
        doctype_stats = self._audit_doctype_distribution(records)

        # 7. Source distribution
        source_stats = self._audit_source_distribution(records)

        # 8. Suspicious patterns
        suspicious = self._detect_suspicious_patterns(records)

        # 9. Per-record issue summary
        issue_summary = self._summarize_issues(records)

        # 10. Year range filter validation (v0.3.3)
        year_filter_validation = self._validate_year_range(
            year_stats, year_filter_config
        )

        report = {
            "audit_timestamp": datetime.now().isoformat(),
            "audit_version": "v0.3.3",
            "total_records": len(records),
            "field_completeness": self.field_completeness,
            "doi_quality": doi_stats,
            "year_distribution": year_stats,
            "year_filter_validation": year_filter_validation,
            "validity_checks": validity_stats,
            "language_distribution": language_stats,
            "document_type_distribution": doctype_stats,
            "source_distribution": source_stats,
            "suspicious_patterns": suspicious,
            "issue_summary": issue_summary,
            "overall_quality_score": self._calculate_quality_score(),
        }

        self.stats = report
        return report

    def _audit_field_completeness(self, records: List[Dict[str, Any]]):
        """Calculate fill rate for each field."""
        total = len(records)
        self.field_completeness = {}

        for field in self.EXPECTED_FIELDS:
            filled = sum(1 for r in records if r.get(field) and str(r.get(field, "")).strip())
            self.field_completeness[field] = {
                "filled": filled,
                "missing": total - filled,
                "fill_rate": f"{filled / max(total, 1) * 100:.1f}%",
            }

        # Also check runtime fields
        for field in ["Relevance_Level", "Review_Theme", "Research_Method",
                       "Theory_Framework", "Classification_Confidence"]:
            filled = sum(1 for r in records if r.get(field) and str(r.get(field, "")).strip())
            if filled > 0:
                self.field_completeness[field] = {
                    "filled": filled,
                    "missing": total - filled,
                    "fill_rate": f"{filled / max(total, 1) * 100:.1f}%",
                }

    def _audit_doi_quality(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Audit DOI format validity."""
        valid = 0
        invalid = 0
        missing = 0
        invalid_examples: List[str] = []

        for r in records:
            doi = (r.get("doi") or "").strip()
            if not doi:
                missing += 1
            elif self.DOI_PATTERN.match(normalize_doi(doi)):
                valid += 1
            else:
                invalid += 1
                if len(invalid_examples) < 10 and doi:
                    invalid_examples.append(doi)

        total = len(records)
        return {
            "valid": valid,
            "invalid": invalid,
            "missing": missing,
            "valid_rate": f"{valid / max(total, 1) * 100:.1f}%",
            "invalid_examples": invalid_examples,
        }

    def _audit_year_distribution(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze publication year distribution."""
        years = []
        missing = 0
        out_of_range = 0

        for r in records:
            y = r.get("year")
            if y is None or (isinstance(y, str) and not y.strip()):
                missing += 1
            else:
                try:
                    yi = int(y)
                    if 1900 <= yi <= 2030:
                        years.append(yi)
                    else:
                        out_of_range += 1
                except (ValueError, TypeError):
                    missing += 1

        if years:
            year_counter = Counter(years)
            return {
                "min": min(years),
                "max": max(years),
                "median": sorted(years)[len(years) // 2],
                "missing": missing,
                "out_of_range": out_of_range,
                "distribution": {str(y): year_counter[y] for y in sorted(year_counter)},
            }
        return {"min": None, "max": None, "missing": missing, "out_of_range": out_of_range}

    @staticmethod
    def _validate_year_range(
        year_stats: Dict[str, Any],
        filter_config: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Validate that actual year range is within the requested range.

        Args:
            year_stats: Year distribution stats from _audit_year_distribution
            filter_config: Optional dict with requested_start, requested_end,
                          out_of_range_count, out_of_range_file

        Returns:
            Validation dict with status, requested/actual range, out_of_range count
        """
        if not filter_config:
            return {"year_filter_status": "NOT_CONFIGURED"}

        requested_start = filter_config.get("requested_start")
        requested_end = filter_config.get("requested_end")
        actual_min = year_stats.get("min")
        actual_max = year_stats.get("max")
        out_of_range_count = filter_config.get("out_of_range_count", 0)

        status = "PASS"
        issues = []

        if requested_start is not None and actual_min is not None:
            if actual_min < requested_start:
                status = "FAIL"
                issues.append(
                    f"Oldest record year={actual_min} is before requested start={requested_start}"
                )

        if requested_end is not None and actual_max is not None:
            if actual_max > requested_end:
                status = "FAIL"
                issues.append(
                    f"Newest record year={actual_max} is after requested end={requested_end}"
                )

        if out_of_range_count > 0:
            status = "FAIL"
            issues.append(
                f"{out_of_range_count} out-of-range records were filtered (see out_of_range_records.xlsx)"
            )

        return {
            "requested_year_range": f"{requested_start} – {requested_end}"
                if requested_start and requested_end else "N/A",
            "actual_year_range": f"{actual_min} – {actual_max}"
                if actual_min is not None and actual_max is not None else "N/A",
            "out_of_range_records_count": out_of_range_count,
            "out_of_range_file": filter_config.get("out_of_range_file", ""),
            "year_filter_status": status,
            "year_filter_issues": issues,
        }

    @staticmethod
    def _safe_str(value) -> str:
        """Convert a value to string safely, handling NaN and None."""
        if value is None:
            return ""
        if isinstance(value, float) and math.isnan(value):
            return ""
        if isinstance(value, (int, float)):
            return str(int(value)) if isinstance(value, float) and value == int(value) else str(value)
        return str(value)

    def _audit_value_validity(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Check value validity issues."""
        empty_title = 0
        short_title = 0  # < 10 chars
        all_caps_title = 0
        placeholder_abstract = 0
        email_in_author = 0
        non_numeric_citation = 0

        for r in records:
            title = self._safe_str(r.get("title")).strip()
            abstract = self._safe_str(r.get("abstract")).strip().lower()
            authors = self._safe_str(r.get("authors")).strip()

            if not title:
                empty_title += 1
            elif len(title) < 10:
                short_title += 1

            if title and title == title.upper() and len(title) > 20:
                all_caps_title += 1

            if abstract and len(abstract) < 50 and abstract:
                placeholder_abstract += 1

            if "@" in authors:
                email_in_author += 1

            cc = r.get("citation_count")
            if cc is not None:
                try:
                    int(cc)
                except (ValueError, TypeError):
                    non_numeric_citation += 1

        return {
            "empty_title": empty_title,
            "short_title_under_10_chars": short_title,
            "all_caps_titles": all_caps_title,
            "placeholder_abstracts_under_50_chars": placeholder_abstract,
            "email_in_author_field": email_in_author,
            "non_numeric_citation_count": non_numeric_citation,
        }

    def _audit_language_distribution(self, records: List[Dict[str, Any]]) -> Dict[str, int]:
        """Count records by language."""
        lang_counter = Counter()
        for r in records:
            lang = (r.get("language") or "unknown").strip().lower()
            if not lang:
                lang = "unknown"
            lang_counter[lang] += 1
        return dict(lang_counter.most_common())

    def _audit_doctype_distribution(self, records: List[Dict[str, Any]]) -> Dict[str, int]:
        """Count records by document type."""
        dt_counter = Counter()
        for r in records:
            dt = (r.get("document_type") or "unknown").strip()
            if not dt:
                dt = "unknown"
            dt_counter[dt] += 1
        return dict(dt_counter.most_common())

    def _audit_source_distribution(self, records: List[Dict[str, Any]]) -> Dict[str, int]:
        """Count records by source database."""
        src_counter = Counter()
        for r in records:
            src = (r.get("source_database") or "unknown").strip()
            if not src:
                src = "unknown"
            src_counter[src] += 1
        return dict(src_counter.most_common())

    def _detect_suspicious_patterns(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect suspicious patterns in records."""
        suspicious = []

        # Check for near-duplicate titles (fuzzy)
        import difflib
        titles = [
            (i, re.sub(r"[^a-z0-9\s]", "", (r.get("title") or "").lower().strip()))
            for i, r in enumerate(records)
        ]
        titles = [(i, re.sub(r"\s+", " ", t).strip()) for i, t in titles if len(t) > 20]

        checked = set()
        for i in range(len(titles)):
            for j in range(i + 1, len(titles)):
                idx_a, title_a = titles[i]
                idx_b, title_b = titles[j]
                if (idx_a, idx_b) in checked:
                    continue
                checked.add((idx_a, idx_b))
                ratio = difflib.SequenceMatcher(None, title_a, title_b).ratio()
                if 0.75 <= ratio < 0.90:  # Similar but not caught by dedup
                    suspicious.append({
                        "type": "near_duplicate_title",
                        "record_a": idx_a,
                        "record_b": idx_b,
                        "title_a": records[idx_a].get("title", "")[:80],
                        "title_b": records[idx_b].get("title", "")[:80],
                        "similarity": f"{ratio:.2f}",
                        "severity": "medium" if ratio >= 0.85 else "low",
                    })

        # Check for records with no source URL
        for i, r in enumerate(records):
            if not r.get("url") and not r.get("source_url") and not r.get("doi"):
                if r.get("source_database", "") not in ("SAMPLE_DATA", "Local_Import"):
                    suspicious.append({
                        "type": "no_identifier",
                        "record": i,
                        "title": str(r.get("title", ""))[:80],
                        "severity": "high",
                    })

        # Check for possible wrong-year records
        for i, r in enumerate(records):
            year = r.get("year")
            if year and isinstance(year, (int, float)) and int(year) > 2026:
                suspicious.append({
                    "type": "future_year",
                    "record": i,
                    "title": str(r.get("title", ""))[:80],
                    "year": int(year),
                    "severity": "medium",
                })

        return suspicious

    def _summarize_issues(self, records: List[Dict[str, Any]]) -> Dict[str, int]:
        """Summarize per-record issues."""
        summary: Dict[str, int] = defaultdict(int)

        for i, r in enumerate(records):
            # Check DOI
            doi = (r.get("doi") or "").strip()
            if not doi:
                summary["records_missing_doi"] += 1
            elif not self.DOI_PATTERN.match(normalize_doi(doi)):
                summary["records_invalid_doi"] += 1

            # Check title
            title = (r.get("title") or "").strip()
            if not title:
                summary["records_missing_title"] += 1
            elif len(title) < 10:
                summary["records_short_title"] += 1

            # Check abstract
            abstract = (r.get("abstract") or "").strip()
            if not abstract:
                summary["records_missing_abstract"] += 1
            elif len(abstract) < 50:
                summary["records_short_abstract"] += 1

            # Check authors
            authors = (r.get("authors") or "").strip()
            if not authors:
                summary["records_missing_authors"] += 1

            # Check year
            year = r.get("year")
            if year is None or (isinstance(year, str) and not year.strip()):
                summary["records_missing_year"] += 1

            # Check source_database
            if not r.get("source_database"):
                summary["records_missing_source"] += 1

        return dict(summary)

    def _calculate_quality_score(self) -> str:
        """Calculate an overall quality score letter grade."""
        if not self.field_completeness:
            return "F"

        # Calculate average fill rate across core fields
        core_fields = ["title", "authors", "year", "journal", "abstract", "doi"]
        rates = []
        for f in core_fields:
            if f in self.field_completeness:
                rate_str = self.field_completeness[f].get("fill_rate", "0%")
                rates.append(float(rate_str.replace("%", "")))

        if not rates:
            return "F"

        avg = sum(rates) / len(rates)

        if avg >= 95:
            return "A"
        elif avg >= 85:
            return "B"
        elif avg >= 70:
            return "C"
        elif avg >= 50:
            return "D"
        else:
            return "F"

    def _empty_report(self) -> Dict[str, Any]:
        return {
            "audit_timestamp": datetime.now().isoformat(),
            "audit_version": "v0.3.1",
            "total_records": 0,
            "error": "No records to audit",
        }

    def save_report(self, report: Dict[str, Any], output_dir: Path) -> Path:
        """Save the audit report as a markdown file.

        Args:
            report: Audit report dict from audit()
            output_dir: Directory to save report in

        Returns:
            Path to the saved report file
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        filepath = output_dir / "data_quality_audit_report.md"

        with open(filepath, "w", encoding="utf-8") as f:
            f.write("# Data Quality Audit Report\n\n")
            f.write(f"**Version**: {report.get('audit_version', '?')}\n")
            f.write(f"**Timestamp**: {report.get('audit_timestamp', '?')}\n")
            f.write(f"**Total Records**: {report.get('total_records', 0)}\n")
            f.write(f"**Overall Quality Score**: {report.get('overall_quality_score', '?')}\n\n")

            # Field completeness
            fc = report.get("field_completeness", {})
            if fc:
                f.write("## Field Completeness\n\n")
                f.write("| Field | Filled | Missing | Fill Rate |\n")
                f.write("|-------|--------|---------|----------|\n")
                for field, stats in fc.items():
                    f.write(f"| {field} | {stats['filled']} | {stats['missing']} | {stats['fill_rate']} |\n")

            # DOI quality
            doi_q = report.get("doi_quality", {})
            if doi_q:
                f.write("\n## DOI Quality\n\n")
                f.write(f"- **Valid**: {doi_q.get('valid', 0)}\n")
                f.write(f"- **Invalid**: {doi_q.get('invalid', 0)}\n")
                f.write(f"- **Missing**: {doi_q.get('missing', 0)}\n")
                f.write(f"- **Valid rate**: {doi_q.get('valid_rate', '0%')}\n")
                if doi_q.get("invalid_examples"):
                    f.write("\n### Invalid DOI Examples\n\n")
                    for ex in doi_q["invalid_examples"]:
                        f.write(f"- `{ex}`\n")

            # Year distribution
            yd = report.get("year_distribution", {})
            if yd:
                f.write("\n## Year Distribution\n\n")
                f.write(f"- **Range**: {yd.get('min', '?')} – {yd.get('max', '?')}\n")
                f.write(f"- **Missing**: {yd.get('missing', 0)}\n")
                f.write(f"- **Out of range**: {yd.get('out_of_range', 0)}\n")
                dist = yd.get("distribution", {})
                if dist and len(dist) <= 30:
                    f.write("\n| Year | Count |\n")
                    f.write("|------|-------|\n")
                    for year, count in dist.items():
                        f.write(f"| {year} | {count} |\n")

            # Year filter validation (v0.3.3)
            yfv = report.get("year_filter_validation", {})
            if yfv and yfv.get("year_filter_status") != "NOT_CONFIGURED":
                f.write("\n## Year Filter Validation (v0.3.3)\n\n")
                f.write(f"- **Requested year range**: {yfv.get('requested_year_range', 'N/A')}\n")
                f.write(f"- **Actual year range**: {yfv.get('actual_year_range', 'N/A')}\n")
                f.write(f"- **Out-of-range records count**: {yfv.get('out_of_range_records_count', 0)}\n")
                f.write(f"- **Out-of-range file**: {yfv.get('out_of_range_file', 'N/A')}\n")
                f.write(f"- **Year filter status**: **{yfv.get('year_filter_status', '?')}**\n")
                issues = yfv.get("year_filter_issues", [])
                if issues:
                    f.write(f"\n### Issues\n\n")
                    for issue in issues:
                        f.write(f"- {issue}\n")

            # Validity checks
            vc = report.get("validity_checks", {})
            if vc:
                f.write("\n## Validity Checks\n\n")
                for check, count in vc.items():
                    f.write(f"- **{check}**: {count}\n")

            # Language distribution
            ld = report.get("language_distribution", {})
            if ld:
                f.write("\n## Language Distribution\n\n")
                for lang, count in ld.items():
                    f.write(f"- **{lang}**: {count}\n")

            # Document type distribution
            dtd = report.get("document_type_distribution", {})
            if dtd:
                f.write("\n## Document Type Distribution\n\n")
                for dt, count in dtd.items():
                    f.write(f"- **{dt}**: {count}\n")

            # Source distribution
            sd = report.get("source_distribution", {})
            if sd:
                f.write("\n## Source Distribution\n\n")
                for src, count in sd.items():
                    f.write(f"- **{src}**: {count}\n")

            # Issue summary
            iss = report.get("issue_summary", {})
            if iss:
                f.write("\n## Issue Summary\n\n")
                for issue, count in iss.items():
                    f.write(f"- **{issue}**: {count}\n")

            # Suspicious patterns
            sp = report.get("suspicious_patterns", [])
            if sp:
                f.write("\n## Suspicious Patterns\n\n")
                for s in sp[:50]:
                    f.write(f"- [{s.get('severity', '?').upper()}] **{s['type']}**: "
                            f"{s.get('title_a', s.get('title', ''))[:60]}"
                            f"{' ~ ' + s.get('title_b', '')[:60] if s.get('title_b') else ''}\n")
                if len(sp) > 50:
                    f.write(f"\n*... and {len(sp) - 50} more patterns.*\n")

        self.logger.info(f"Saved audit report: {filepath}")
        return filepath

    def save_xlsx(self, report: Dict[str, Any], output_dir: Path) -> Optional[Path]:
        """Save audit data as XLSX if pandas is available."""
        if pd is None:
            self.logger.warning("pandas not available, skipping XLSX audit report")
            return None

        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        filepath = output_dir / "data_quality_audit.xlsx"

        with pd.ExcelWriter(filepath, engine="openpyxl") as writer:
            # Field completeness
            fc = report.get("field_completeness", {})
            if fc:
                rows = [{"Field": f, **s} for f, s in fc.items()]
                pd.DataFrame(rows).to_excel(writer, sheet_name="Field_Completeness", index=False)

            # DOI quality
            doi_q = report.get("doi_quality", {})
            if doi_q:
                rows = [
                    {"Metric": "Valid", "Count": doi_q.get("valid", 0)},
                    {"Metric": "Invalid", "Count": doi_q.get("invalid", 0)},
                    {"Metric": "Missing", "Count": doi_q.get("missing", 0)},
                ]
                pd.DataFrame(rows).to_excel(writer, sheet_name="DOI_Quality", index=False)

            # Year distribution
            yd = report.get("year_distribution", {})
            dist = yd.get("distribution", {})
            if dist:
                rows = [{"Year": int(y), "Count": c} for y, c in dist.items()]
                pd.DataFrame(rows).to_excel(writer, sheet_name="Year_Distribution", index=False)

            # Distributions
            for name, key in [
                ("Language", "language_distribution"),
                ("Document_Type", "document_type_distribution"),
                ("Source", "source_distribution"),
            ]:
                data = report.get(key, {})
                if data:
                    rows = [{"Category": k, "Count": v} for k, v in data.items()]
                    pd.DataFrame(rows).to_excel(writer, sheet_name=name, index=False)

            # Validity checks
            vc = report.get("validity_checks", {})
            if vc:
                rows = [{"Check": k, "Count": v} for k, v in vc.items()]
                pd.DataFrame(rows).to_excel(writer, sheet_name="Validity_Checks", index=False)

            # Issue summary
            iss = report.get("issue_summary", {})
            if iss:
                rows = [{"Issue": k, "Count": v} for k, v in iss.items()]
                pd.DataFrame(rows).to_excel(writer, sheet_name="Issue_Summary", index=False)

        self.logger.info(f"Saved audit XLSX: {filepath}")
        return filepath
