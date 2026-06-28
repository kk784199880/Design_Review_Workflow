#!/usr/bin/env python3
"""
Standalone OA PDF lookup and optional download script.

Usage:
    python scripts/find_oa_pdfs.py --project-dir projects/Your_Project
    python scripts/find_oa_pdfs.py --project-dir projects/Your_Project --download --max-downloads 20
    python scripts/find_oa_pdfs.py --project-dir projects/Your_Project --email researcher@institution.edu
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.pdf_finder import PDFFinder
from src.utils import setup_logging
from src.config_loader import get_config


def main():
    parser = argparse.ArgumentParser(
        description="Design Review Workflow - OA PDF Finder",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--project-dir", type=str, required=True,
        help="Path to project directory containing real_literature_matrix.xlsx"
    )
    parser.add_argument(
        "--email", type=str, default="",
        help="Unpaywall email (uses config default if omitted)"
    )
    parser.add_argument(
        "--download", action="store_true", default=False,
        help="Download OA PDFs (default: only look up status)"
    )
    parser.add_argument(
        "--max-downloads", type=int, default=50,
        help="Max PDFs to download (default: 50)"
    )

    args = parser.parse_args()
    logger = setup_logging("INFO")
    config_loader = get_config()

    project_dir = Path(args.project_dir)
    if not project_dir.exists():
        print(f"ERROR: Project directory not found: {project_dir}")
        sys.exit(1)

    email = args.email or config_loader.unpaywall_email
    if not email:
        print("WARNING: No Unpaywall email set. OA checks will be limited.")
        print("Set email via --email or UNPAYWALL_EMAIL env var / config.yaml")
    else:
        print(f"Using Unpaywall email: {email}")

    # Load records from literature matrix
    matrix_path = None
    for candidate in [
        "06_analysis/real_literature_matrix.xlsx",
        "06_analysis/sample_literature_matrix.xlsx",
        "06_analysis/literature_matrix.xlsx",
    ]:
        p = project_dir / candidate
        if p.exists():
            matrix_path = p
            break

    if matrix_path is None:
        # Try loading from raw JSON
        raw_dir = project_dir / "02_metadata_raw"
        all_json = raw_dir / "all_raw_consolidated.json"
        if all_json.exists():
            import json
            records = json.loads(all_json.read_text(encoding="utf-8"))
            print(f"Loaded {len(records)} records from all_raw_consolidated.json")
        else:
            print(f"ERROR: No literature matrix or raw data found in {project_dir}")
            sys.exit(1)
    else:
        import pandas as pd
        df = pd.read_excel(matrix_path)
        records = df.to_dict(orient="records")
        print(f"Loaded {len(records)} records from {matrix_path.name}")

    finder = PDFFinder()

    # Check OA status
    print(f"Checking OA status for {len(records)} records...")
    finder.check_oa_status(records, unpaywall_email=email)
    finder.save_oa_report(project_dir)
    finder.save_unavailable_report(records, project_dir)

    oa_count = sum(1 for r in records if r.get("open_access_status") == "open")
    print(f"OA status: {oa_count} open, {len(records) - oa_count} not open")

    # Download if requested
    if args.download:
        pdf_dir = project_dir / "04_pdfs" / "oa_downloads"
        print(f"Downloading OA PDFs (max {args.max_downloads}) to {pdf_dir}...")
        dl_stats = finder.download_oa_pdfs(records, pdf_dir, max_downloads=args.max_downloads)
        print(f"Download complete: {dl_stats['succeeded']} succeeded, "
              f"{dl_stats['failed']} failed, {dl_stats['skipped']} skipped")
    else:
        print("Use --download to download OA PDFs.")

    print("Done.")


if __name__ == "__main__":
    main()
