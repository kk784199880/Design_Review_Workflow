"""
AI output validator for v0.4.0 AI Reading Layer.
Validates AI-generated literature cards against source metadata.
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class AIOutputValidator:
    """Validates AI-generated output against original metadata records.

    Checks for:
    - Valid literature_id references
    - Title/DOI/author match against source
    - Hallucination detection
    - Missing required fields
    - Confidence assessment
    """

    REQUIRED_FIELDS = [
        "literature_id", "title", "research_object", "research_problem",
        "theory_framework", "method", "main_findings",
    ]

    def __init__(self):
        self.logger = logging.getLogger("DesignReview.AIOutputValidator")
        self.issues: List[Dict[str, Any]] = []
        self.stats: Dict[str, int] = {
            "total_validated": 0,
            "passed": 0,
            "warnings": 0,
            "failed": 0,
        }

    def validate_card(
        self,
        card: Dict[str, Any],
        source_record: Dict[str, Any],
        card_index: int = 0,
    ) -> Dict[str, Any]:
        """Validate a single AI-generated literature card against its source.

        Args:
            card: AI-generated literature card dict
            source_record: Original metadata record from ai_reading_pool
            card_index: Card number for reporting

        Returns:
            Validation result dict with status, issues, and risk level
        """
        issues = []
        warnings = []

        # 1. Check literature_id exists
        lid = card.get("literature_id", "")
        if not lid:
            issues.append("MISSING: literature_id")
        else:
            expected_id = self._make_literature_id(source_record, card_index)
            if lid != expected_id and lid != f"LIT_{card_index:03d}":
                warnings.append(f"literature_id mismatch: got '{lid}', expected '{expected_id}'")

        # 2. Title match check
        card_title = (card.get("title") or "").strip().lower()
        src_title = (source_record.get("title") or "").strip().lower()
        if not card_title:
            issues.append("MISSING: title")
        elif src_title and not self._titles_similar(card_title, src_title):
            warnings.append(f"Title mismatch: card title differs from source")

        # 3. Hallucinated DOI check
        card_doi = card.get("doi", "")
        src_doi = source_record.get("doi", "")
        if card_doi and src_doi and card_doi.strip() != src_doi.strip():
            warnings.append(f"DOI mismatch: card has '{card_doi}', source has '{src_doi}'")
        if card_doi and not src_doi:
            warnings.append(f"POTENTIAL HALLUCINATION: DOI '{card_doi}' not in source record")

        # 4. Unknown author check
        card_authors = card.get("authors", "")
        src_authors = source_record.get("authors", "")
        if card_authors and src_authors:
            if not self._authors_overlap(card_authors, src_authors):
                warnings.append("Author mismatch: card authors differ from source")

        # 5. Year mismatch check
        card_year = card.get("year")
        src_year = source_record.get("year")
        if card_year and src_year:
            try:
                if int(card_year) != int(src_year):
                    warnings.append(f"Year mismatch: card={card_year}, source={src_year}")
            except (ValueError, TypeError):
                pass

        # 6. Hallucinated journal check
        card_journal = card.get("journal", "")
        src_journal = source_record.get("journal", "")
        if card_journal and src_journal:
            if card_journal.strip().lower() != src_journal.strip().lower():
                warnings.append("Journal name differs from source record")

        # 7. Missing required fields
        for field in self.REQUIRED_FIELDS:
            val = card.get(field)
            if val is None or (isinstance(val, str) and not val.strip()):
                issues.append(f"MISSING: {field}")
            elif isinstance(val, list) and len(val) == 0:
                issues.append(f"EMPTY: {field}")

        # 8. Confidence check
        confidence = (card.get("confidence") or "").lower()
        if confidence in ("low", "very_low"):
            warnings.append(f"Low AI confidence: {confidence}")

        # 9. Needs manual check
        needs_manual = card.get("needs_manual_check", False)
        if needs_manual:
            warnings.append("Flagged as needs_manual_check")

        # 10. AI reading mode check
        ai_mode = card.get("ai_reading_mode", "")
        if ai_mode == "metadata_only":
            warnings.append("Card generated from metadata only (no abstract/PDF)")

        # Determine status
        if issues:
            status = "FAIL"
        elif warnings:
            status = "WARN"
        else:
            status = "PASS"

        hallucination_risk = "HIGH" if any("HALLUCINATION" in w.upper() for w in warnings) else (
            "MEDIUM" if warnings else "LOW"
        )

        result = {
            "card_index": card_index,
            "literature_id": lid,
            "title": card.get("title", ""),
            "status": status,
            "issues": issues,
            "warnings": warnings,
            "hallucination_risk": hallucination_risk,
            "needs_manual_check": needs_manual,
            "confidence": confidence,
        }

        # Update stats
        self.stats["total_validated"] += 1
        if status == "PASS":
            self.stats["passed"] += 1
        elif status == "WARN":
            self.stats["warnings"] += 1
        else:
            self.stats["failed"] += 1

        self.issues.append(result)
        return result

    def validate_all(
        self,
        cards: List[Dict[str, Any]],
        source_records: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """Validate all cards against source records.

        Args:
            cards: List of AI-generated literature cards
            source_records: List of original metadata records

        Returns:
            List of validation results
        """
        self.issues = []
        self.stats = {k: 0 for k in self.stats}

        # Build source lookup by index
        for i, card in enumerate(cards):
            if i < len(source_records):
                self.validate_card(card, source_records[i], i + 1)
            else:
                self.stats["total_validated"] += 1
                self.stats["failed"] += 1
                self.issues.append({
                    "card_index": i + 1,
                    "literature_id": card.get("literature_id", ""),
                    "status": "FAIL",
                    "issues": ["No matching source record"],
                    "warnings": [],
                    "hallucination_risk": "HIGH",
                    "needs_manual_check": True,
                    "confidence": "unknown",
                })

        return self.issues

    def save_report(
        self, output_dir: Path, prefix: str = "ai_output_validation"
    ) -> Tuple[Path, Path]:
        """Save validation report as XLSX and MD.

        Args:
            output_dir: Directory for reports
            prefix: Filename prefix

        Returns:
            (xlsx_path, md_path) tuple
        """
        output_dir.mkdir(parents=True, exist_ok=True)

        # XLSX report
        import pandas as pd
        xlsx_path = output_dir / f"{prefix}_report.xlsx"
        if self.issues:
            df = pd.DataFrame(self.issues)
            df.to_excel(xlsx_path, index=False)
        else:
            pd.DataFrame([{"status": "no_data"}]).to_excel(xlsx_path, index=False)

        # MD report
        md_path = output_dir / f"{prefix}_report.md"
        md = self._build_md_report()
        md_path.write_text(md, encoding="utf-8")

        self.logger.info(f"Validation reports saved: {xlsx_path}, {md_path}")
        return xlsx_path, md_path

    def _build_md_report(self) -> str:
        """Build markdown validation report."""
        lines = [
            "# AI Output Validation Report",
            "",
            f"**Total validated**: {self.stats['total_validated']}",
            f"**Passed**: {self.stats['passed']}",
            f"**Warnings**: {self.stats['warnings']}",
            f"**Failed**: {self.stats['failed']}",
            "",
            "## Issues Detail",
            "",
        ]

        for iss in self.issues:
            if iss["status"] == "PASS":
                continue
            lines.append(f"### Card {iss['card_index']}: {iss.get('literature_id', '?')}")
            lines.append(f"- **Status**: {iss['status']}")
            lines.append(f"- **Hallucination Risk**: {iss['hallucination_risk']}")
            if iss.get("issues"):
                for i in iss["issues"]:
                    lines.append(f"  - [ISSUE] {i}")
            if iss.get("warnings"):
                for w in iss["warnings"]:
                    lines.append(f"  - [WARN] {w}")
            lines.append("")

        if self.stats["failed"] == 0 and self.stats["warnings"] == 0:
            lines.append("All cards passed validation. No issues found.")

        return "\n".join(lines)

    @staticmethod
    def _make_literature_id(record: Dict[str, Any], index: int) -> str:
        """Generate a literature ID from record metadata."""
        doi = record.get("doi", "")
        if doi:
            doi_suffix = doi.split("/")[-1].replace(".", "_")[:20]
            return f"LIT_{doi_suffix}"
        return f"LIT_{index:03d}"

    @staticmethod
    def _titles_similar(t1: str, t2: str) -> bool:
        """Check if two titles are roughly similar."""
        t1 = t1.lower().strip().rstrip(".")
        t2 = t2.lower().strip().rstrip(".")
        if t1 == t2:
            return True
        if len(t1) > 30 and len(t2) > 30:
            if t1[:30] == t2[:30]:
                return True
            if t1[-30:] == t2[-30:]:
                return True
        return False

    @staticmethod
    def _authors_overlap(a1: str, a2: str) -> bool:
        """Check if two author strings have any overlap."""
        names1 = {n.strip().lower() for n in a1.replace(";", ",").split(",") if n.strip()}
        names2 = {n.strip().lower() for n in a2.replace(";", ",").split(",") if n.strip()}
        if not names1 or not names2:
            return True  # Can't check, assume ok
        return len(names1 & names2) > 0
