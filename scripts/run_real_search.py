#!/usr/bin/env python3
"""
Run a real literature search using the Design Review Workflow.

Usage:
    python scripts/run_real_search.py --topic "Generative AI in Design Education"
    python scripts/run_real_search.py --topic "Your Topic" --review-type "Systematic Review" --max-results 100
    python scripts/run_real_search.py --topic "Your Topic" --start-year 2020 --end-year 2025 --max-results 50

This script performs real API calls to OpenAlex and Crossref.
Requires internet connection. Results are real academic metadata.

IMPORTANT: This performs real searches. Results depend on network and API availability.
Do NOT use sample data - this is for actual research.
"""

import argparse
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.main import DesignReviewWorkflow
from src.utils import setup_logging
from src.config_loader import get_config


def main():
    parser = argparse.ArgumentParser(
        description="Design Review Workflow - Real Literature Search",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--topic", type=str, required=True,
        help="Research topic (required)"
    )
    parser.add_argument(
        "--review-type", type=str, default="Scoping Review",
        help="Review type (default: Scoping Review)"
    )
    parser.add_argument(
        "--start-year", type=int, default=2015,
        help="Start year (default: 2015)"
    )
    parser.add_argument(
        "--end-year", type=int, default=2026,
        help="End year (default: 2026)"
    )
    parser.add_argument(
        "--max-results", type=int, default=100,
        help="Max results per database (default: 100)"
    )
    parser.add_argument(
        "--language", type=str, default="English",
        help="Target language (default: English)"
    )
    parser.add_argument(
        "--databases", type=str, default="OpenAlex,Crossref",
        help="Databases to query (default: OpenAlex,Crossref)"
    )
    parser.add_argument(
        "--cn", action="store_true", default=False,
        help="Generate Chinese writing template"
    )
    parser.add_argument(
        "--no-en", action="store_true", default=False,
        help="Skip English writing template"
    )

    args = parser.parse_args()

    logger = setup_logging("INFO")
    config_loader = get_config()

    print()
    print("=" * 60)
    print("  Design Review Workflow - REAL SEARCH")
    print("=" * 60)
    print(f"  Topic: {args.topic}")
    print(f"  Review Type: {args.review_type}")
    print(f"  Time Range: {args.start_year}-{args.end_year}")
    print(f"  Max Results (per DB): {args.max_results}")
    print(f"  Databases: {args.databases}")
    print(f"  Data Mode: REAL (live API calls)")
    print()
    print("  NOTE: This queries real academic databases.")
    print("  Network access required.")
    print("=" * 60)
    print()

    config = {
        "topic": args.topic,
        "language": args.language,
        "review_type": args.review_type,
        "time_range": {"start": args.start_year, "end": args.end_year},
        "databases": [d.strip() for d in args.databases.split(",")],
        "generate_cn_template": args.cn,
        "generate_en_template": not args.no_en,
        "ai_model": "local",
        "max_results": args.max_results,
    }

    print("Starting search...")
    wf = DesignReviewWorkflow()
    project_dir = wf.run(config, use_sample_data=False)

    # Print final statistics
    print()
    print("=" * 60)
    print("  SEARCH COMPLETE - Statistics")
    print("=" * 60)
    print(f"  Project folder: {project_dir}")
    print()

    # Count records from saved files
    try:
        from src.metadata_fetcher import MetadataFetcher
        import json

        oa_count = 0
        cr_count = 0

        raw_dir = project_dir / "02_metadata_raw"
        oa_file = raw_dir / "openalex_raw.json"
        cr_file = raw_dir / "crossref_raw.json"

        if oa_file.exists():
            oa_data = json.loads(oa_file.read_text(encoding="utf-8"))
            oa_count = len(oa_data)
        if cr_file.exists():
            cr_data = json.loads(cr_file.read_text(encoding="utf-8"))
            cr_count = len(cr_data)

        print(f"  OpenAlex records: {oa_count}")
        print(f"  Crossref records: {cr_count}")
        print(f"  Merged records: {oa_count + cr_count}")
    except Exception as e:
        print(f"  (Could not read raw stats: {e})")
        oa_count = "?"
        cr_count = "?"

    # OA stats
    try:
        oa_report = project_dir / "04_pdfs" / "oa_status_report.md"
        if oa_report.exists():
            content = oa_report.read_text(encoding="utf-8")
            print(f"  OA PDFs found: see {oa_report.name}")
    except Exception:
        pass

    print(f"  Matrix path: 06_analysis/real_literature_matrix.xlsx")
    print(f"  Search log path: 01_search_logs/real_search_log.xlsx")
    print(f"  Duplicate report: 03_metadata_cleaned/real_duplicate_report.md")
    print(f"  Verification report: 03_metadata_cleaned/verification_report.md")
    print()
    print("  Next steps:")
    print(f"    1. Review search strategy: {project_dir}/00_project_config/search_strategy.md")
    print(f"    2. Screen literature: {project_dir}/06_analysis/real_literature_matrix.xlsx")
    print(f"    3. Read and fill reading cards: {project_dir}/05_reading_cards/")
    print(f"    4. Use AI prompts: {project_dir}/09_ai_prompts/")
    print("=" * 60)

    return project_dir


if __name__ == "__main__":
    main()
