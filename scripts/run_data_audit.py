#!/usr/bin/env python3
"""
Run data quality audit on an existing project.

Usage:
    python scripts/run_data_audit.py --project-dir projects/Your_Project
    python scripts/run_data_audit.py --project-dir projects/Your_Project --output-dir custom/path

Produces:
  - data_quality_audit_report.md (markdown report)
  - data_quality_audit.xlsx (Excel workbook with multiple sheets)
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.data_quality_auditor import DataQualityAuditor
from src.utils import setup_logging


# Mapping from matrix column names to auditor field names
MATRIX_TO_AUDITOR_FIELDS = {
    "Title": "title",
    "Authors": "authors",
    "Year": "year",
    "Journal": "journal",
    "DOI": "doi",
    "Abstract": "abstract",
    "Keywords": "keywords",
    "Database": "source_database",
    "Citation_Count": "citation_count",
    "Open_Access": "open_access_status",
    "PDF_URL": "pdf_url",
    "Document_Type": "document_type",
    "Language": "language",
    "Source_URL": "url",
    "URL": "url",
}


def _normalize_record(record: dict) -> dict:
    """Convert matrix-format record keys to auditor-expected lowercase keys."""
    import math
    normalized = {}
    for key, value in record.items():
        norm_key = MATRIX_TO_AUDITOR_FIELDS.get(key, key)
        # Convert NaN to None so field checks work correctly
        if isinstance(value, float) and math.isnan(value):
            value = None
        normalized[norm_key] = value
    return normalized


def load_records(project_dir: Path) -> list:
    """Load records from project directory. Tries multiple sources."""
    # Try literature matrix first
    for candidate in [
        "06_analysis/real_literature_matrix.xlsx",
        "06_analysis/sample_literature_matrix.xlsx",
        "06_analysis/literature_matrix.xlsx",
        "06_analysis/quality_literature_matrix.xlsx",
    ]:
        p = project_dir / candidate
        if p.exists():
            import pandas as pd
            df = pd.read_excel(p)
            records = df.to_dict(orient="records")
            records = [_normalize_record(r) for r in records]
            print(f"Loaded {len(records)} records from {candidate}")
            return records

    # Try cleaned JSON
    clean_dir = project_dir / "03_metadata_cleaned"
    for candidate in ["real_unique_cleaned.json", "sample_unique_cleaned.json"]:
        p = clean_dir / candidate
        if p.exists():
            records = json.loads(p.read_text(encoding="utf-8"))
            print(f"Loaded {len(records)} records from {candidate}")
            return records

    # Try consolidated raw
    raw = project_dir / "02_metadata_raw" / "all_raw_consolidated.json"
    if raw.exists():
        records = json.loads(raw.read_text(encoding="utf-8"))
        print(f"Loaded {len(records)} records from all_raw_consolidated.json")
        return records

    raise FileNotFoundError(f"No records found in {project_dir}")


def main():
    parser = argparse.ArgumentParser(
        description="Design Review Workflow v0.3.2 - Data Quality Audit",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--project-dir", type=str, required=True,
        help="Path to project directory"
    )
    parser.add_argument(
        "--output-dir", type=str, default="",
        help="Custom output directory (default: 06_analysis/ in project dir)"
    )

    args = parser.parse_args()
    logger = setup_logging("INFO")

    project_dir = Path(args.project_dir)
    if not project_dir.exists():
        print(f"ERROR: Project directory not found: {project_dir}")
        sys.exit(1)

    output_dir = Path(args.output_dir) if args.output_dir else project_dir / "06_analysis"

    print()
    print("=" * 60)
    print("  Design Review Workflow v0.3.2 - DATA QUALITY AUDIT")
    print("=" * 60)
    print(f"  Project: {project_dir.name}")
    print(f"  Output: {output_dir}")
    print("=" * 60)
    print()

    # Load records
    print("Loading records...")
    records = load_records(project_dir)

    # Try to read year filter config from project topic.yaml
    year_filter_config = None
    topic_yaml = project_dir / "00_project_config" / "topic.yaml"
    if topic_yaml.exists():
        try:
            import yaml
            topic_data = yaml.safe_load(topic_yaml.read_text(encoding="utf-8"))
            if topic_data and "time_range" in topic_data:
                tr = topic_data["time_range"]
                # Check for out-of-range records file
                oor_file = project_dir / "03_metadata_cleaned" / "out_of_range_records.xlsx"
                oor_count = 0
                if oor_file.exists():
                    import pandas as pd
                    try:
                        oor_df = pd.read_excel(oor_file)
                        oor_count = len(oor_df)
                    except Exception:
                        pass
                year_filter_config = {
                    "requested_start": tr.get("start"),
                    "requested_end": tr.get("end"),
                    "out_of_range_count": oor_count,
                    "out_of_range_file": str(oor_file),
                }
                print(f"  Year filter config loaded: {tr.get('start')} – {tr.get('end')}")
        except Exception as e:
            print(f"  Note: Could not read year filter config: {e}")

    # Run audit
    print("Running data quality audit...")
    auditor = DataQualityAuditor()
    report = auditor.audit(records, year_filter_config)

    # Save reports
    md_path = auditor.save_report(report, output_dir)
    xlsx_path = auditor.save_xlsx(report, output_dir)

    # Print summary
    print()
    print("=" * 60)
    print("  AUDIT COMPLETE")
    print("=" * 60)
    print(f"  Total records: {report['total_records']}")
    print(f"  Quality score: {report['overall_quality_score']}")
    print()
    print("  Field completeness:")
    for field, stats in report.get("field_completeness", {}).items():
        flag = " !" if float(stats["fill_rate"].rstrip("%")) < 80 else ""
        print(f"    {field}: {stats['fill_rate']}{flag}")

    if report.get("suspicious_patterns"):
        print(f"\n  Suspicious patterns found: {len(report['suspicious_patterns'])}")
        for s in report["suspicious_patterns"][:5]:
            print(f"    - [{s.get('severity', '?')}] {s['type']}: {s.get('title', s.get('title_a', ''))[:60]}")

    print(f"\n  Reports:")
    print(f"    Markdown: {md_path}")
    if xlsx_path:
        print(f"    Excel: {xlsx_path}")
    print("=" * 60)


if __name__ == "__main__":
    main()
