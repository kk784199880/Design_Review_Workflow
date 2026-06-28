#!/usr/bin/env python3
"""
Run a demonstration of the Design Review Workflow.

Usage:
    python scripts/run_demo.py                    # Default: sample mode
    python scripts/run_demo.py --sample           # Sample data demo
    python scripts/run_demo.py --real --topic "Generative AI in Design Education" --max-results 20
    python scripts/run_demo.py --real --topic "Your Topic" --start-year 2018 --end-year 2025 --max-results 30

This script demonstrates all workflow steps.
Use --sample for demo/testing. Use --real for actual research with live APIs.

IMPORTANT: --sample mode uses SAMPLE DATA only. All DOIs are illustrative.
DO NOT use sample data for actual research.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.main import DesignReviewWorkflow
from src.utils import setup_logging


def build_config(args) -> dict:
    """Build project configuration from CLI arguments."""
    return {
        "topic": args.topic,
        "language": args.language,
        "review_type": args.review_type,
        "time_range": {"start": args.start_year, "end": args.end_year},
        "databases": args.databases.split(",") if args.databases else ["OpenAlex", "Crossref"],
        "generate_cn_template": args.cn,
        "generate_en_template": args.en,
        "ai_model": "local",
        "max_results": args.max_results,
    }


def run_sample():
    """Run demo with sample data."""
    logger = setup_logging("INFO")

    print()
    print("=" * 60)
    print("  Design Review Workflow - SAMPLE DEMO")
    print("=" * 60)
    print()
    print("  *** WARNING: SAMPLE DATA ONLY ***")
    print("  *** All DOIs are illustrative - NOT real papers ***")
    print("  *** This is a demo of the workflow structure ***")
    print("  *** For real research, use: python scripts/run_demo.py --real ***")
    print()
    print("=" * 60)

    config = {
        "topic": "Generative AI in Design Education",
        "language": "English",
        "review_type": "Scoping Review",
        "time_range": {"start": 2015, "end": 2026},
        "databases": ["OpenAlex", "Crossref", "Semantic Scholar", "Unpaywall"],
        "generate_cn_template": True,
        "generate_en_template": True,
        "ai_model": "local",
        "inclusion_criteria": [
            "Peer-reviewed journal articles",
            "Focus on generative AI in design education contexts",
            "Published 2015-2026",
            "English language",
        ],
        "exclusion_criteria": [
            "Conference abstracts without full text",
            "Editorials, book reviews, opinion pieces",
            "Non-English publications",
        ],
    }

    wf = DesignReviewWorkflow()
    project_dir = wf.run(config, use_sample_data=True)

    print()
    print("=" * 60)
    print("  SAMPLE DEMO COMPLETE")
    print("=" * 60)
    print()
    print(f"  Project: {project_dir}")
    print()
    print("  [OK] Project created")
    print("  [OK] Search queries generated")
    print("  [OK] SAMPLE metadata saved (12 records)")
    print("  [OK] Literature matrix (sample_literature_matrix.xlsx)")
    print("  [OK] Reading card templates generated")
    print("  [OK] Review outlines (EN + CN)")
    print()
    print("  Generated files:")
    listing_dir = project_dir
    print(f"   - Search strategy: 00_project_config/search_strategy.md")
    print(f"   - Literature matrix: 06_analysis/sample_literature_matrix.xlsx")
    print(f"   - Reading cards: 05_reading_cards/")
    print(f"   - EN Outline: 07_writing/review_outline_en.md")
    print(f"   - CN Outline: 07_writing/review_outline_cn.md")
    print(f"   - BibTeX: 08_exports/references.bib")
    print(f"   - RIS: 08_exports/references.ris")
    print()

    cards_dir = project_dir / "05_reading_cards"
    card_files = sorted(cards_dir.glob("*.md")) if cards_dir.exists() else []
    print(f"  Reading cards: {len(card_files)} generated")
    print()
    print("  Next step for real research:")
    print("    python scripts/run_demo.py --real --topic \"Your Topic\" --max-results 50")
    print()
    print("=" * 60)
    return project_dir


def run_real(args):
    """Run demo with real API data."""
    logger = setup_logging("INFO")

    print()
    print("=" * 60)
    print("  Design Review Workflow - REAL SEARCH")
    print("=" * 60)
    print()
    print(f"  Topic: {args.topic}")
    print(f"  Review Type: {args.review_type}")
    print(f"  Time Range: {args.start_year}-{args.end_year}")
    print(f"  Max Results: {args.max_results} per database")
    print(f"  Data Mode: REAL (live API calls)")
    print()
    print("=" * 60)

    config = build_config(args)

    wf = DesignReviewWorkflow()
    project_dir = wf.run(config, use_sample_data=False)

    print()
    print("=" * 60)
    print("  REAL SEARCH COMPLETE")
    print("=" * 60)
    print()
    print(f"  Project: {project_dir}")
    print()
    print("  [OK] Project created")
    print("  [OK] Search queries generated")
    print("  [OK] Real metadata fetched")
    print("  [OK] Literature matrix (real_literature_matrix.xlsx)")
    print("  [OK] Reading card templates generated")
    print("  [OK] Review outlines generated")
    print()
    print("  Generated files:")
    print(f"   - Search strategy: 00_project_config/search_strategy.md")
    print(f"   - Literature matrix: 06_analysis/real_literature_matrix.xlsx")
    print(f"   - Search log: 01_search_logs/real_search_log.xlsx")
    print(f"   - Duplicate report: 03_metadata_cleaned/real_duplicate_report.md")
    print(f"   - Reading cards: 05_reading_cards/")
    print(f"   - Review outlines: 07_writing/")
    print(f"   - Verification report: 03_metadata_cleaned/verification_report.md")
    print()
    print("=" * 60)
    return project_dir


def main():
    parser = argparse.ArgumentParser(
        description="Design Review Workflow Demo",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--sample", action="store_true", default=False,
        help="Run in sample data mode (default if --real not specified)"
    )
    parser.add_argument(
        "--real", action="store_true", default=False,
        help="Run with real API calls"
    )
    parser.add_argument(
        "--topic", type=str, default="Generative AI in Design Education",
        help="Research topic (for --real mode)"
    )
    parser.add_argument(
        "--language", type=str, default="English",
        help="Target language: English, Chinese, Bilingual"
    )
    parser.add_argument(
        "--review-type", type=str, default="Scoping Review",
        help="Review type: 'Scoping Review', 'Systematic Review', etc."
    )
    parser.add_argument(
        "--start-year", type=int, default=2015,
        help="Start year for search range"
    )
    parser.add_argument(
        "--end-year", type=int, default=2026,
        help="End year for search range"
    )
    parser.add_argument(
        "--max-results", type=int, default=20,
        help="Max results per database"
    )
    parser.add_argument(
        "--databases", type=str, default="OpenAlex,Crossref",
        help="Comma-separated database list"
    )
    parser.add_argument(
        "--cn", action="store_true", default=False,
        help="Generate Chinese writing template"
    )
    parser.add_argument(
        "--en", action="store_true", default=True,
        help="Generate English writing template (default: True)"
    )

    args = parser.parse_args()

    if not args.real and not args.sample:
        # Default to sample mode
        args.sample = True

    if args.sample:
        run_sample()
    else:
        run_real(args)


if __name__ == "__main__":
    main()
