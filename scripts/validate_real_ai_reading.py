#!/usr/bin/env python3
"""
v0.4.1 Real AI Reading Validation Script.

Validates AI-generated reading outputs against source metadata records.
Checks batch completeness, JSON validity, literature_id integrity,
hallucination detection, and readiness for v0.5 writing.

Usage:
    python scripts/validate_real_ai_reading.py \
        --project "projects/20260627_Generative_AI_in_Design_Education"
    python scripts/validate_real_ai_reading.py \
        --project "projects/20260627_Generative_AI_in_Design_Education" \
        --strict
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd


EXPECTED_BATCH_COUNT = 10
EXPECTED_CARDS_PER_BATCH = 5
EXPECTED_TOTAL_CARDS = 50


class RealAIReadingValidator:
    """Validates real AI reading outputs for v0.4.1."""

    def __init__(self, project_dir: Path, strict: bool = False, quiet: bool = False):
        self.project_dir = Path(project_dir)
        self.strict = strict
        self.quiet = quiet
        self.ai_dir = self.project_dir / "10_ai_reading"
        self.outputs_dir = self.ai_dir / "ai_outputs"
        self.pool_path = self.project_dir / "07_candidate_pools" / "ai_reading_pool.xlsx"

        self.source_records: List[Dict[str, Any]] = []
        self.source_lookup: Dict[str, Dict[str, Any]] = {}
        self.results: Dict[str, Any] = {
            "project": self.project_dir.name,
            "timestamp": datetime.now().isoformat(),
            "checks": [],
            "errors": [],
            "warnings": [],
            "stats": {},
            "readiness": "NOT_READY_FOR_V0.5_WRITING",
        }
        self._all_cards: List[Dict[str, Any]] = []

    def _log(self, *args, **kwargs):
        """Print only if not in quiet mode."""
        if not self.quiet:
            print(*args, **kwargs)

    # ------------------------------------------------------------------
    # Main validation pipeline
    # ------------------------------------------------------------------

    def run(self) -> Dict[str, Any]:
        """Run complete validation pipeline."""
        self._log("=" * 70)
        self._log("  v0.4.1 Real AI Reading Validation")
        self._log("=" * 70)

        # Step 0: Load source data
        self._load_source_records()

        # Step 1: Check outputs directory exists
        check = self._check_outputs_directory_exists()
        self.results["checks"].append(check)
        if not check["passed"]:
            self.results["errors"].append(check["message"])
            self._print_result(check)
            self._finalize()
            return self.results
        self._print_result(check)

        # Step 2: Check batch count
        check = self._check_batch_count()
        self.results["checks"].append(check)
        if not check["passed"]:
            self.results["errors"].append(check["message"])
        self._print_result(check)

        # Step 3: Check each batch
        batch_files = sorted(self.outputs_dir.glob("batch_*_output.json"))
        for bf in batch_files:
            self._validate_batch_file(bf)

        # Step 4: Cross-batch checks
        self._cross_batch_checks()

        # Step 5: Check needs_manual_check and confidence distribution
        self._check_quality_distribution()

        # Step 6: Determine readiness
        self._determine_readiness()

        # Step 7: Save report
        report_path = self._save_report()
        self.results["report_path"] = str(report_path)

        self._finalize()
        return self.results

    # ------------------------------------------------------------------
    # Individual checks
    # ------------------------------------------------------------------

    def _load_source_records(self):
        """Load source ai_reading_pool records."""
        if not self.pool_path.exists():
            self._log(f"  WARNING: ai_reading_pool not found at {self.pool_path}")
            return

        df = pd.read_excel(self.pool_path)
        self.source_records = df.to_dict(orient="records")
        for r in self.source_records:
            doi = (r.get("doi") or "").strip()
            title = (r.get("title") or "").strip().lower()
            if doi:
                self.source_lookup[doi] = r
            if title:
                self.source_lookup[f"title:{title}"] = r

    def _check_outputs_directory_exists(self) -> Dict[str, Any]:
        """Check that ai_outputs directory exists."""
        passed = self.outputs_dir.exists()
        return {
            "check": "ai_outputs_directory_exists",
            "passed": passed,
            "message": "ai_outputs directory found" if passed
            else f"ai_outputs directory NOT found: {self.outputs_dir}",
        }

    def _check_batch_count(self) -> Dict[str, Any]:
        """Check that all 10 batch outputs exist."""
        batch_files = sorted(self.outputs_dir.glob("batch_*_output.json"))
        found = len(batch_files)
        passed = found == EXPECTED_BATCH_COUNT
        msg = (
            f"Batch outputs: {found}/{EXPECTED_BATCH_COUNT} found"
            if passed else
            f"Batch outputs: {found}/{EXPECTED_BATCH_COUNT} found — MISSING {EXPECTED_BATCH_COUNT - found}"
        )
        self.results["stats"]["batch_outputs_found"] = found
        self.results["stats"]["batch_outputs_expected"] = EXPECTED_BATCH_COUNT
        return {"check": "batch_count", "passed": passed, "message": msg}

    def _validate_batch_file(self, batch_path: Path):
        """Validate a single batch output file."""
        batch_id = batch_path.stem.replace("_output", "")
        self._log(f"\n  Validating {batch_path.name}...")

        # Check 1: Valid JSON
        try:
            raw = batch_path.read_text(encoding="utf-8")
            # Strip markdown fences if present
            raw = raw.strip()
            if raw.startswith("```"):
                lines = raw.split("\n")
                lines = [l for l in lines if not l.startswith("```")]
                raw = "\n".join(lines)
            data = json.loads(raw)
        except json.JSONDecodeError as e:
            self.results["errors"].append(f"{batch_id}: Invalid JSON — {e}")
            self._add_check(f"{batch_id}_valid_json", False, f"Invalid JSON: {e}")
            return
        self._add_check(f"{batch_id}_valid_json", True, "Valid JSON")

        # Check 2: Has literature_cards key
        cards = data.get("literature_cards", [])
        if not isinstance(cards, list):
            self.results["errors"].append(f"{batch_id}: 'literature_cards' is not a list")
            self._add_check(f"{batch_id}_has_cards_array", False, "Missing literature_cards array")
            return
        self._add_check(f"{batch_id}_has_cards_array", True, f"literature_cards array with {len(cards)} entries")

        # Check 3: Card count
        card_count = len(cards)
        if card_count != EXPECTED_CARDS_PER_BATCH:
            msg = f"Expected {EXPECTED_CARDS_PER_BATCH} cards, got {card_count}"
            self.results["warnings"].append(f"{batch_id}: {msg}")
            self._add_check(f"{batch_id}_card_count", False, msg)
        else:
            self._add_check(f"{batch_id}_card_count", True, f"{card_count} cards")

        # Check 4: Validate each card
        for i, card in enumerate(cards):
            self._validate_card(card, batch_id, i)

    def _validate_card(self, card: Dict[str, Any], batch_id: str, index: int):
        """Validate a single literature card."""
        lid = card.get("literature_id", "")
        prefix = f"{batch_id}/card[{index}]"

        # Required identity fields
        for field in ["literature_id", "title", "authors", "year", "doi"]:
            val = card.get(field)
            if val is None or (isinstance(val, str) and not val.strip()):
                msg = f"Missing required field: {field}"
                if field in ("doi",):
                    self.results["warnings"].append(f"{prefix}: {msg}")
                else:
                    self.results["errors"].append(f"{prefix}: {msg}")

        # Hallucination checks
        self._check_hallucination(card, prefix)

        # Required analysis fields
        for field in ["research_object", "research_problem", "design_field"]:
            val = card.get(field, "")
            if not val or (isinstance(val, str) and not val.strip()):
                self.results["warnings"].append(f"{prefix}: Empty field '{field}'")

    def _check_hallucination(self, card: Dict[str, Any], prefix: str):
        """Check for hallucinated fields."""
        doi = (card.get("doi") or "").strip()
        title = (card.get("title") or "").strip()
        authors = (card.get("authors") or "").strip()
        year = str(card.get("year", "")).strip()

        # DOI check
        if doi and doi not in self.source_lookup:
            self.results["warnings"].append(
                f"{prefix}: DOI '{doi[:80]}' not found in source records — potential hallucination"
            )
            self.results["stats"]["hallucinated_doi"] = (
                self.results["stats"].get("hallucinated_doi", 0) + 1
            )

        # Title check
        title_key = f"title:{title.lower()}"
        if title and title_key not in self.source_lookup:
            # Try DOI-based lookup
            if doi and doi in self.source_lookup:
                src_title = (self.source_lookup[doi].get("title") or "").strip().lower()
                if title.lower() != src_title:
                    self.results["warnings"].append(
                        f"{prefix}: Title differs from source — potential hallucination"
                    )
                    self.results["stats"]["hallucinated_title"] = (
                        self.results["stats"].get("hallucinated_title", 0) + 1
                    )
            elif not doi:
                self.results["warnings"].append(
                    f"{prefix}: Cannot verify title — no DOI to cross-reference"
                )

        # Author check
        if doi and doi in self.source_lookup:
            src_authors = (self.source_lookup[doi].get("authors") or "").strip()
            if authors and src_authors:
                if not self._authors_overlap(authors, src_authors):
                    self.results["warnings"].append(
                        f"{prefix}: Authors differ from source — potential hallucination"
                    )
                    self.results["stats"]["hallucinated_author"] = (
                        self.results["stats"].get("hallucinated_author", 0) + 1
                    )

        # Year check
        if doi and doi in self.source_lookup:
            src_year = str(self.source_lookup[doi].get("year", "")).strip()
            if year and src_year and year != src_year:
                self.results["warnings"].append(
                    f"{prefix}: Year mismatch — card={year}, source={src_year}"
                )
                self.results["stats"]["hallucinated_year"] = (
                    self.results["stats"].get("hallucinated_year", 0) + 1
                )

    def _cross_batch_checks(self):
        """Run checks across all batches."""
        self._log("\n  Running cross-batch checks...")

        all_batch_files = sorted(self.outputs_dir.glob("batch_*_output.json"))
        all_cards = []
        all_ids = []
        id_counter: Dict[str, int] = {}

        for bf in all_batch_files:
            try:
                raw = bf.read_text(encoding="utf-8").strip()
                if raw.startswith("```"):
                    lines = raw.split("\n")
                    lines = [l for l in lines if not l.startswith("```")]
                    raw = "\n".join(lines)
                data = json.loads(raw)
                cards = data.get("literature_cards", [])
                all_cards.extend(cards)
                for c in cards:
                    lid = c.get("literature_id", "")
                    if lid:
                        all_ids.append(lid)
                        id_counter[lid] = id_counter.get(lid, 0) + 1
            except Exception as e:
                self.results["errors"].append(f"Cannot parse {bf.name} for cross-checks: {e}")

        # Total cards
        total = len(all_cards)
        self.results["stats"]["total_cards_imported"] = total
        self.results["stats"]["total_cards_expected"] = EXPECTED_TOTAL_CARDS

        if total == EXPECTED_TOTAL_CARDS:
            self._add_check("total_card_count", True, f"{total}/{EXPECTED_TOTAL_CARDS} cards")
        else:
            msg = f"Total cards: {total}/{EXPECTED_TOTAL_CARDS}"
            self.results["errors"].append(msg)
            self._add_check("total_card_count", False, msg)

        # Unknown literature_ids
        unknown_ids = [lid for lid in all_ids if lid not in self.source_lookup]
        # Also check by DOI-based lookup
        actually_unknown = []
        for lid in unknown_ids:
            found = False
            for card in all_cards:
                if card.get("literature_id") == lid:
                    doi = (card.get("doi") or "").strip()
                    if doi and doi in self.source_lookup:
                        found = True
                        break
            if not found:
                actually_unknown.append(lid)

        self.results["stats"]["unknown_literature_ids"] = len(actually_unknown)
        if actually_unknown:
            self.results["errors"].append(
                f"Unknown literature_ids: {actually_unknown[:10]}"
            )
            self._add_check("unknown_literature_ids", False, f"{len(actually_unknown)} unknown IDs")
        else:
            self._add_check("unknown_literature_ids", True, "All literature_ids recognized")

        # Duplicated literature_ids
        duplicates = {lid: cnt for lid, cnt in id_counter.items() if cnt > 1}
        self.results["stats"]["duplicated_literature_ids"] = len(duplicates)
        if duplicates:
            dup_list = [f"{lid}(x{cnt})" for lid, cnt in list(duplicates.items())[:10]]
            self.results["errors"].append(f"Duplicated literature_ids: {dup_list}")
            self._add_check("duplicated_literature_ids", False, f"{len(duplicates)} duplicates")
        else:
            self._add_check("duplicated_literature_ids", True, "No duplicates")

        # Store for quality checks
        self._all_cards = all_cards

    def _check_quality_distribution(self):
        """Check confidence and needs_manual_check distribution."""
        cards = getattr(self, "_all_cards", [])
        if not cards:
            return

        high_conf = sum(1 for c in cards if (c.get("confidence") or "").lower() == "high")
        med_conf = sum(1 for c in cards if (c.get("confidence") or "").lower() == "medium")
        low_conf = sum(1 for c in cards if (c.get("confidence") or "").lower() == "low")
        needs_check = sum(1 for c in cards if c.get("needs_manual_check", False))

        self.results["stats"]["high_confidence_cards"] = high_conf
        self.results["stats"]["medium_confidence_cards"] = med_conf
        self.results["stats"]["low_confidence_cards"] = low_conf
        self.results["stats"]["cards_needing_manual_check"] = needs_check

        self._add_check(
            "confidence_distribution",
            True,
            f"High={high_conf}, Medium={med_conf}, Low={low_conf}, NeedsCheck={needs_check}"
        )

    def _determine_readiness(self):
        """Determine if the project is ready for v0.5 writing."""
        errors = self.results["errors"]
        stats = self.results["stats"]

        # Readiness conditions
        batch_count_ok = stats.get("batch_outputs_found", 0) == EXPECTED_BATCH_COUNT
        total_cards_ok = stats.get("total_cards_imported", 0) == EXPECTED_TOTAL_CARDS
        no_unknown_ids = stats.get("unknown_literature_ids", 1) == 0
        no_duplicates = stats.get("duplicated_literature_ids", 1) == 0
        no_hallucinated_doi = stats.get("hallucinated_doi", 1) == 0
        no_hallucinated_author = stats.get("hallucinated_author", 1) == 0
        no_hallucinated_year = stats.get("hallucinated_year", 1) == 0

        critical_ok = all([
            batch_count_ok,
            total_cards_ok,
            no_unknown_ids,
            no_duplicates,
        ])

        all_ok = critical_ok and all([
            no_hallucinated_doi,
            no_hallucinated_author,
            no_hallucinated_year,
        ])

        if all_ok:
            self.results["readiness"] = "READY_FOR_V0.5_WRITING"
        elif critical_ok:
            self.results["readiness"] = "READY_FOR_V0.5_WRITING" if not self.strict else "NOT_READY_FOR_V0.5_WRITING"
        else:
            self.results["readiness"] = "NOT_READY_FOR_V0.5_WRITING"

    # ------------------------------------------------------------------
    # Report generation
    # ------------------------------------------------------------------

    def _save_report(self) -> Path:
        """Save validation report to summary_reports directory."""
        report_dir = self.ai_dir / "summary_reports"
        report_dir.mkdir(parents=True, exist_ok=True)

        report_path = report_dir / "v0.4.1_real_ai_reading_report.md"
        report_md = self._build_report_md()
        report_path.write_text(report_md, encoding="utf-8")
        self._log(f"\n  Report saved: {report_path}")
        return report_path

    def _build_report_md(self) -> str:
        """Build markdown validation report."""
        stats = self.results["stats"]
        checks = self.results["checks"]
        errors = self.results["errors"]
        warnings = self.results["warnings"]

        lines = [
            "# v0.4.1 Real AI Reading Validation Report",
            "",
            f"**Project**: {self.results['project']}",
            f"**Timestamp**: {self.results['timestamp']}",
            f"**Strict mode**: {self.strict}",
            "",
            "---",
            "",
            "## Summary",
            "",
            f"| Metric | Value |",
            f"|--------|-------|",
            f"| Batch outputs expected | {EXPECTED_BATCH_COUNT} |",
            f"| Batch outputs found | {stats.get('batch_outputs_found', 0)} |",
            f"| Total cards expected | {EXPECTED_TOTAL_CARDS} |",
            f"| Total cards imported | {stats.get('total_cards_imported', 0)} |",
            f"| High confidence | {stats.get('high_confidence_cards', 0)} |",
            f"| Medium confidence | {stats.get('medium_confidence_cards', 0)} |",
            f"| Low confidence | {stats.get('low_confidence_cards', 0)} |",
            f"| Needs manual check | {stats.get('cards_needing_manual_check', 0)} |",
            f"| Hallucinated DOI | {stats.get('hallucinated_doi', 0)} |",
            f"| Hallucinated author | {stats.get('hallucinated_author', 0)} |",
            f"| Hallucinated year | {stats.get('hallucinated_year', 0)} |",
            f"| Unknown literature IDs | {stats.get('unknown_literature_ids', 0)} |",
            f"| Duplicated literature IDs | {stats.get('duplicated_literature_ids', 0)} |",
            "",
            "---",
            "",
            "## Check Results",
            "",
        ]

        for check in checks:
            icon = "PASS" if check["passed"] else "FAIL"
            lines.append(f"- [{icon}] {check['check']}: {check['message']}")

        if errors:
            lines.append("")
            lines.append("## Errors")
            lines.append("")
            for e in errors[:30]:
                lines.append(f"- [ERROR] {e}")

        if warnings:
            lines.append("")
            lines.append("## Warnings")
            lines.append("")
            for w in warnings[:30]:
                lines.append(f"- [WARN] {w}")

        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append(f"## Final Decision: {self.results['readiness']}")
        lines.append("")

        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _add_check(self, name: str, passed: bool, message: str):
        """Add a check result."""
        self.results["checks"].append({
            "check": name,
            "passed": passed,
            "message": message,
        })

    def _print_result(self, check: Dict[str, Any]):
        """Print a check result."""
        icon = "[PASS]" if check["passed"] else "[FAIL]"
        self._log(f"  {icon} {check['check']}: {check['message']}")

    def _finalize(self):
        """Print final summary."""
        self._log()
        self._log("=" * 70)
        self._log(f"  Decision: {self.results['readiness']}")
        self._log("=" * 70)
        self._log(f"  Errors: {len(self.results['errors'])}")
        self._log(f"  Warnings: {len(self.results['warnings'])}")
        self._log(f"  Checks passed: {sum(1 for c in self.results['checks'] if c['passed'])}/{len(self.results['checks'])}")
        self._log()

    @staticmethod
    def _authors_overlap(a1: str, a2: str) -> bool:
        """Check if two author strings have any overlap."""
        names1 = {n.strip().lower() for n in a1.replace(";", ",").split(",") if n.strip()}
        names2 = {n.strip().lower() for n in a2.replace(";", ",").split(",") if n.strip()}
        if not names1 or not names2:
            return True
        return len(names1 & names2) > 0


# ------------------------------------------------------------------
# CLI
# ------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Validate real AI reading outputs for v0.4.1"
    )
    parser.add_argument(
        "--project", required=True,
        help="Path to project directory (e.g., projects/20260627_Generative_AI_in_Design_Education)"
    )
    parser.add_argument(
        "--strict", action="store_true",
        help="Enable strict mode (hallucination warnings become failures)"
    )
    parser.add_argument(
        "--json", action="store_true",
        help="Output results as JSON"
    )
    args = parser.parse_args()

    project_dir = Path(args.project)
    if not project_dir.exists():
        print(f"ERROR: Project directory not found: {project_dir}", file=sys.stderr)
        sys.exit(1)

    validator = RealAIReadingValidator(project_dir, strict=args.strict, quiet=args.json)
    results = validator.run()

    if args.json:
        print(json.dumps({"readiness": results["readiness"]}, indent=2))

    # Exit code
    if results["readiness"] == "READY_FOR_V0.5_WRITING":
        sys.exit(0)
    elif results["readiness"] == "NOT_READY_FOR_V0.5_WRITING":
        has_errors = len(results.get("errors", [])) > 0
        sys.exit(1 if has_errors else 0)
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()
