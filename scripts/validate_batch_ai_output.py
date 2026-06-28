#!/usr/bin/env python3
"""
Validate AI reading batch output against the source AI reading pool.

Usage:
    python scripts/validate_batch_ai_output.py --project projects/20260628_153515_Sustainable_Industrial_Design --batch 1
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Set

import pandas as pd


def load_project(project_path: Path):
    """Load the corrected AI reading pool."""
    pool_path = project_path / "07_candidate_pools" / "ai_reading_pool.xlsx"
    if not pool_path.exists():
        print(f"ERROR: AI reading pool not found: {pool_path}")
        sys.exit(1)
    df = pd.read_excel(pool_path)
    return df.to_dict("records")


def get_batch_ids(records: List[Dict], batch_num: int, batch_size: int = 5):
    """Get the set of literature_ids that belong to the given batch."""
    # Sort same as batch generation
    sorted_records = sorted(
        records,
        key=lambda r: (
            0 if r.get("Relevance_Level") == "high" else
            1 if r.get("Relevance_Level") == "medium" else 2
        ),
    )
    start = (batch_num - 1) * batch_size
    end = start + batch_size
    batch = sorted_records[start:end]
    return {f"LIT-{batch_num:02d}-{i+1:02d}": r for i, r in enumerate(batch)}


def validate_json_format(content: str) -> tuple:
    """Try to parse as JSON. Return (success, data_or_error)."""
    # Strip markdown fences if present
    content = content.strip()
    if content.startswith("```"):
        # Remove code fences
        lines = content.split("\n")
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        content = "\n".join(lines)

    try:
        data = json.loads(content)
        return True, data
    except json.JSONDecodeError as e:
        return False, str(e)


def validate_batch_output(
    batch_output: Dict,
    expected_ids: Dict[str, Dict],
    pool_records: List[Dict],
    batch_num: int,
    report_path: Path,
) -> Dict:
    """Run all validation checks. Returns results dict."""
    results = {
        "batch_num": batch_num,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "checks": [],
        "errors": [],
        "warnings": [],
        "passed": 0,
        "failed": 0,
        "warning_count": 0,
    }

    def add_check(name: str, passed: bool, detail: str = ""):
        results["checks"].append({"name": name, "passed": passed, "detail": detail})
        if passed:
            results["passed"] += 1
        else:
            results["failed"] += 1

    def add_error(msg: str):
        results["errors"].append(msg)
        results["failed"] += 1

    def add_warning(msg: str):
        results["warnings"].append(msg)
        results["warning_count"] += 1

    # ── Check 1: JSON has batch_id ───────────────────────────────────
    batch_id = batch_output.get("batch_id", "")
    add_check("Has batch_id", bool(batch_id), f"batch_id={batch_id}")

    # ── Check 2: Has records array ───────────────────────────────────
    records_out = batch_output.get("records", [])
    add_check("Has records array", isinstance(records_out, list),
              f"records count={len(records_out) if isinstance(records_out, list) else 'NOT_LIST'}")

    if not isinstance(records_out, list):
        return results

    # ── Check 3: Record count ────────────────────────────────────────
    add_check("Record count matches batch size",
              len(records_out) == len(expected_ids),
              f"expected={len(expected_ids)}, got={len(records_out)}")

    # ── Check each record ────────────────────────────────────────────
    output_ids = set()
    for rec in records_out:
        if not isinstance(rec, dict):
            add_error(f"Record is not a dict: {type(rec)}")
            continue

        lit_id = rec.get("literature_id", "")
        output_ids.add(lit_id)

        # ── 4: literature_id belongs to this batch ──────────────────
        if lit_id not in expected_ids:
            add_error(f"literature_id '{lit_id}' does NOT belong to batch_{batch_num:02d}")
            continue

        source = expected_ids[lit_id]
        source_title = source.get("title", "")
        source_doi = source.get("doi", "")
        source_authors = str(source.get("authors", ""))
        source_year = str(source.get("year", ""))
        source_journal = str(source.get("journal", ""))
        source_reading_level = source.get("ai_reading_level", "metadata_only")

        # ── 5: Title not fabricated ─────────────────────────────────
        out_title = rec.get("title", "")
        if out_title and out_title != source_title:
            add_warning(f"{lit_id}: Title differs from source. "
                        f"Output='{out_title[:60]}...' vs Source='{source_title[:60]}...'")

        # ── 6: DOI not fabricated ───────────────────────────────────
        out_doi = rec.get("DOI", "")
        if out_doi and out_doi != source_doi:
            add_error(f"{lit_id}: DOI FABRICATED. Output='{out_doi}' vs Source='{source_doi}'")

        # ── 7: Authors not fabricated ───────────────────────────────
        out_authors = str(rec.get("authors", ""))
        if out_authors and out_authors != source_authors:
            add_warning(f"{lit_id}: Authors differ. Check if this is formatting or fabrication.")

        # ── 8: Year not fabricated ──────────────────────────────────
        out_year = str(rec.get("year", ""))
        if out_year and out_year != source_year:
            add_error(f"{lit_id}: Year FABRICATED. Output='{out_year}' vs Source='{source_year}'")

        # ── 9: Journal not fabricated ───────────────────────────────
        out_journal = str(rec.get("journal_venue", ""))
        if out_journal and out_journal != source_journal:
            add_warning(f"{lit_id}: Journal differs. Output='{out_journal[:40]}' vs Source='{source_journal[:40]}'")

        # ── 10: reading_level_used is valid ─────────────────────────
        reading_used = rec.get("reading_level_used", "")
        valid_levels = [
            "full_text", "full_text_url_available",
            "full_text_url_available__accessed",
            "full_text_url_available__downgraded_to_abstract",
            "abstract_only", "metadata_only"
        ]
        if reading_used not in valid_levels:
            add_error(f"{lit_id}: Invalid reading_level_used='{reading_used}'. "
                      f"Must be one of: {valid_levels}")

        # ── 11: abstract_only must NOT claim full_text_read ─────────
        if "downgraded" in reading_used or "abstract_only" in reading_used:
            for claim in rec.get("evidence_claims", []):
                ev_level = claim.get("evidence_level", "")
                if ev_level == "full_text_read":
                    add_error(f"{lit_id}: abstract_only/downgraded paper has "
                              f"evidence_level='full_text_read'. This is not allowed.")

        # ── 12: metadata_only must NOT generate substantive claims ──
        if reading_used == "metadata_only":
            claims = rec.get("evidence_claims", [])
            if len(claims) > 0:
                substantive = [c for c in claims
                               if c.get("evidence_level") != "metadata_only"]
                if substantive:
                    add_error(f"{lit_id}: metadata_only paper has {len(substantive)} "
                              f"substantive claims. Only metadata_only claims allowed.")

        # ── 13: Each claim has evidence_level ───────────────────────
        for i, claim in enumerate(rec.get("evidence_claims", [])):
            if "evidence_level" not in claim:
                add_error(f"{lit_id} claim {i+1}: missing evidence_level")

        # ── 14: Each claim has confidence ───────────────────────────
        for i, claim in enumerate(rec.get("evidence_claims", [])):
            if "confidence" not in claim:
                add_error(f"{lit_id} claim {i+1}: missing confidence")
            else:
                conf = claim.get("confidence")
                if not isinstance(conf, (int, float)) or conf < 0 or conf > 1:
                    add_error(f"{lit_id} claim {i+1}: confidence={conf} out of range [0.0, 1.0]")

        # ── 15: needs_manual_check field exists ─────────────────────
        if "needs_manual_check" not in rec:
            add_error(f"{lit_id}: missing needs_manual_check field")

        # ── 16: reading_level_note exists ───────────────────────────
        if "reading_level_note" not in rec:
            add_warning(f"{lit_id}: missing reading_level_note")

        # ── 17: URL access fields exist ─────────────────────────────
        if "url_access_attempted" not in rec:
            add_warning(f"{lit_id}: missing url_access_attempted field")
        if "url_access_successful" not in rec:
            add_warning(f"{lit_id}: missing url_access_successful field")

    # ── 18: All expected IDs present ─────────────────────────────────
    missing = set(expected_ids.keys()) - output_ids
    if missing:
        add_error(f"Missing literature_ids from output: {missing}")
    extra = output_ids - set(expected_ids.keys())
    if extra:
        add_error(f"Unexpected literature_ids in output: {extra}")

    return results


def generate_report(results: Dict, report_path: Path):
    """Write validation report as markdown."""
    lines = []
    lines.append(f"# Batch-{results['batch_num']:02d} Validation Report")
    lines.append("")
    lines.append(f"**Timestamp**: {results['timestamp']}")
    lines.append(f"**Batch**: {results['batch_num']}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append(f"| Metric | Count |")
    lines.append(f"|--------|-------|")
    lines.append(f"| Passed | **{results['passed']}** |")
    lines.append(f"| Failed | **{results['failed']}** |")
    lines.append(f"| Warnings | **{results['warning_count']}** |")
    lines.append("")
    lines.append(f"**Overall**: {'PASS' if results['failed'] == 0 else 'FAIL'}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Check Details")
    lines.append("")
    lines.append("| # | Check | Result | Detail |")
    lines.append("|---|-------|--------|--------|")
    for i, check in enumerate(results["checks"]):
        status = "PASS" if check["passed"] else "FAIL"
        lines.append(f"| {i+1} | {check['name']} | {status} | {check['detail']} |")

    if results["errors"]:
        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append("## Errors")
        lines.append("")
        for err in results["errors"]:
            lines.append(f"- [ERROR] {err}")

    if results["warnings"]:
        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append("## Warnings")
        lines.append("")
        for warn in results["warnings"]:
            lines.append(f"- [WARN] {warn}")

    lines.append("")
    lines.append("---")
    lines.append("")
    verdict = "VALID — No errors found. Output is safe to use." if results["failed"] == 0 else "INVALID — Errors must be fixed before proceeding."
    lines.append(f"**Final Verdict**: {verdict}")
    lines.append("")
    lines.append(f"*Report generated by validate_batch_ai_output.py at {results['timestamp']}*")

    content = "\n".join(lines)
    ensure_dir(report_path.parent)
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(content)

    print(content)
    return content


def ensure_dir(path: Path):
    path.mkdir(parents=True, exist_ok=True)


def main():
    parser = argparse.ArgumentParser(
        description="Validate AI reading batch output"
    )
    parser.add_argument(
        "--project",
        required=True,
        help="Project directory (relative or absolute)",
    )
    parser.add_argument(
        "--batch",
        type=int,
        required=True,
        help="Batch number to validate",
    )
    parser.add_argument(
        "--input",
        help="Path to AI output JSON file. If omitted, expects ./batch_NN_output.json in project dir.",
    )
    args = parser.parse_args()

    # Resolve project path
    project_path = Path(args.project)
    if not project_path.is_absolute():
        cwd = Path.cwd()
        project_path = cwd / args.project
    if not project_path.exists():
        print(f"ERROR: Project not found: {project_path}")
        sys.exit(1)

    print(f"Project: {project_path}")
    print(f"Batch: {args.batch}")
    print()

    # Load pool
    pool = load_project(project_path)
    expected = get_batch_ids(pool, args.batch)
    print(f"Expected literature_ids: {sorted(expected.keys())}")
    print()

    # Load AI output
    if args.input:
        input_path = Path(args.input)
    else:
        batch_label = f"batch_{args.batch:02d}"
        input_path = project_path / "10_ai_reading" / f"{batch_label}_output.json"

    if not input_path.exists():
        print(f"ERROR: AI output file not found: {input_path}")
        print(f"Place the AI's JSON output at: {input_path}")
        print()
        print("Expected location: 10_ai_reading/batch_NN_output.json")
        sys.exit(1)

    print(f"Loading AI output: {input_path}")
    with open(input_path, "r", encoding="utf-8") as f:
        raw = f.read()

    ok, data = validate_json_format(raw)
    if not ok:
        print(f"\nFATAL: Invalid JSON — {data}")
        print("\nRaw content (first 500 chars):")
        print(raw[:500])
        sys.exit(1)

    print("JSON format: VALID")
    print()

    # Validate
    report_dir = project_path / "10_ai_reading" / "validation_reports"
    report_path = report_dir / f"validation_report_batch_{args.batch:02d}.md"
    results = validate_batch_output(data, expected, pool, args.batch, report_path)
    generate_report(results, report_path)

    return results


if __name__ == "__main__":
    main()
