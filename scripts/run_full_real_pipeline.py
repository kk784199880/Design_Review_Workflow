#!/usr/bin/env python3
"""
Run the complete Design Review Workflow (v0.3.2) — all sources + quality layer.

Usage:
    python scripts/run_full_real_pipeline.py --topic "Generative AI in Design Education"
    python scripts/run_full_real_pipeline.py --topic "Your Topic" --review-type "Systematic Review" --max-results 100
    python scripts/run_full_real_pipeline.py --topic "Your Topic" --start-year 2020 --end-year 2025 --max-results 50 --download-oa

This script:
1. Creates a new project
2. Builds search queries for OpenAlex, Crossref, and Semantic Scholar
3. Fetches real metadata from all three sources
4. Deduplicates and cleans records
5. Checks Open Access status via Unpaywall
6. Verifies record integrity
7. Scores relevance (rule-based)
8. Classifies themes, methods, and theories
9. Builds PRISMA flow diagram and statistics
10. Generates publication charts and descriptive statistics
11. Builds literature matrix, reading cards, outlines, and AI prompts

IMPORTANT: All data is real literature from academic databases.
No AI/LLM API calls. No paywall bypass. No PDF auto-download.
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.main import DesignReviewWorkflow
from src.utils import setup_logging
from src.config_loader import get_config


def main():
    parser = argparse.ArgumentParser(
        description="Design Review Workflow v0.3.2 - Full Real Pipeline",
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
        "--databases", type=str, default="OpenAlex,Crossref,Semantic Scholar",
        help="Databases to query (default: OpenAlex,Crossref,Semantic Scholar)"
    )
    parser.add_argument(
        "--cn", action="store_true", default=False,
        help="Generate Chinese writing template"
    )
    parser.add_argument(
        "--no-en", action="store_true", default=False,
        help="Skip English writing template"
    )
    parser.add_argument(
        "--download-oa", action="store_true", default=False,
        help="Download OA PDFs (only for records with open_access_status=open)"
    )

    args = parser.parse_args()

    logger = setup_logging("INFO")
    config_loader = get_config()

    databases = [d.strip() for d in args.databases.split(",")]

    print()
    print("=" * 60)
    print("  Design Review Workflow v0.3.2 - FULL PIPELINE")
    print("=" * 60)
    print(f"  Topic: {args.topic}")
    print(f"  Review Type: {args.review_type}")
    print(f"  Time Range: {args.start_year}-{args.end_year}")
    print(f"  Max Results (per DB): {args.max_results}")
    print(f"  Databases: {args.databases}")
    print(f"  Data Mode: REAL (live API calls)")
    print()
    print("  Pipeline: Search → Dedup(5-level conservative) → OA → Verify →")
    print("            Relevance → Classify → PRISMA → Charts → Outputs →")
    print("            Audit → Candidate Pools (capped at 50)")
    print()
    print("  NOTE: Real API calls to academic databases.")
    print("  Network access required. No AI/LLM APIs used.")
    print("=" * 60)
    print()

    config = {
        "topic": args.topic,
        "language": args.language,
        "review_type": args.review_type,
        "time_range": {"start": args.start_year, "end": args.end_year},
        "databases": databases,
        "generate_cn_template": args.cn,
        "generate_en_template": not args.no_en,
        "ai_model": "local",
        "max_results": args.max_results,
    }

    print("Starting full pipeline...")
    wf = DesignReviewWorkflow()
    project_dir = wf.run(config, use_sample_data=False)

    # Optional: download OA PDFs
    if args.download_oa:
        print()
        print("Downloading OA PDFs...")
        from src.pdf_finder import PDFFinder
        import pandas as pd

        matrix_path = project_dir / "06_analysis" / "real_literature_matrix.xlsx"
        if matrix_path.exists():
            df = pd.read_excel(matrix_path)
            records = df.to_dict(orient="records")
            finder = PDFFinder()
            pdf_dir = project_dir / "04_pdfs" / "oa_downloads"
            dl_stats = finder.download_oa_pdfs(records, pdf_dir)
            print(f"  Downloaded {dl_stats['succeeded']} OA PDFs")

    # Final statistics
    print()
    print("=" * 60)
    print("  FULL PIPELINE COMPLETE - Output Summary")
    print("=" * 60)
    print(f"  Project folder: {project_dir}")
    print()

    # Count records from saved files
    try:
        raw_dir = project_dir / "02_metadata_raw"
        sources = {
            "OpenAlex": "openalex_raw.json",
            "Crossref": "crossref_raw.json",
            "Semantic Scholar": "semantic_scholar_raw.json",
        }
        total = 0
        for name, fname in sources.items():
            fpath = raw_dir / fname
            if fpath.exists():
                data = json.loads(fpath.read_text(encoding="utf-8"))
                print(f"  {name}: {len(data)} records")
                total += len(data)
        print(f"  Total fetched: {total}")
    except Exception as e:
        print(f"  (Could not read raw stats: {e})")

    print()
    print("  Key outputs:")
    print(f"    Search strategy: 00_project_config/search_strategy.md")
    print(f"    Search log: 01_search_logs/real_search_log.xlsx")
    print(f"    Literature matrix: 06_analysis/real_literature_matrix.xlsx")
    print(f"    Duplicate pairs: 03_metadata_cleaned/real_duplicate_pairs.xlsx")
    print(f"    Duplicate groups: 03_metadata_cleaned/real_duplicate_groups.xlsx")
    print(f"    Potential duplicates: 03_metadata_cleaned/real_potential_duplicate_pairs.xlsx")
    print(f"    Cross-source overlap: 03_metadata_cleaned/real_cross_source_overlap.xlsx")
    print(f"    Relevance report: 03_metadata_cleaned/relevance_report.md")
    print(f"    Classification: 06_analysis/classification_report.md")
    print(f"    Classification matrix: 06_analysis/classification_matrix.xlsx")
    print(f"    PRISMA flow SVG: 06_analysis/prisma_flow.svg")
    print(f"    PRISMA counts: 06_analysis/prisma_counts.xlsx")
    print(f"    Charts: 06_analysis/figures/")
    print(f"    Descriptive stats: 06_analysis/descriptive_statistics.xlsx")
    print(f"    Data quality audit: 06_analysis/data_quality_audit_report.md")
    print(f"    Candidate pools: 07_candidate_pools/")
    print(f"    v0.4 manifest: 07_candidate_pools/v0.4_ai_reading_input_manifest.md")
    print(f"    AI prompts: 09_ai_prompts/")
    print()
    print("  Next steps:")
    print(f"    1. Review data quality audit report")
    print(f"    2. Review PRISMA flow and candidate pools")
    print(f"    3. Screen literature matrix for final inclusion")
    print(f"    4. Read full-text papers and fill reading cards")
    print(f"    5. Use AI prompts to draft review sections")
    print("=" * 60)

    return project_dir


if __name__ == "__main__":
    main()
