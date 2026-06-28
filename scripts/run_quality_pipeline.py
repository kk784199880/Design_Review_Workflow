#!/usr/bin/env python3
"""
Run quality modules on an existing project (Steps 7-12).

Usage:
    python scripts/run_quality_pipeline.py --project-dir projects/Your_Project
    python scripts/run_quality_pipeline.py --project-dir projects/Your_Project --download-oa

Runs: Relevance → Classification → PRISMA → Visualization → Audit → Candidate Pools
Uses existing records from the project's literature matrix or cleaned metadata.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.relevance_scorer import RelevanceScorer
from src.classifier import Classifier
from src.prisma_builder import PRISMABuilder
from src.visualizer import Visualizer
from src.data_quality_auditor import DataQualityAuditor
from src.candidate_pool_builder import CandidatePoolBuilder
from src.pdf_finder import PDFFinder
from src.utils import setup_logging


def load_records(project_dir: Path) -> list:
    """Load records from project directory. Tries multiple sources."""
    # Try literature matrix first
    for candidate in [
        "06_analysis/real_literature_matrix.xlsx",
        "06_analysis/sample_literature_matrix.xlsx",
        "06_analysis/literature_matrix.xlsx",
    ]:
        p = project_dir / candidate
        if p.exists():
            import pandas as pd
            df = pd.read_excel(p)
            return df.to_dict(orient="records")

    # Try cleaned JSON
    clean_dir = project_dir / "03_metadata_cleaned"
    for candidate in ["real_unique_cleaned.json", "sample_unique_cleaned.json"]:
        p = clean_dir / candidate
        if p.exists():
            return json.loads(p.read_text(encoding="utf-8"))

    # Try consolidated raw
    raw = project_dir / "02_metadata_raw" / "all_raw_consolidated.json"
    if raw.exists():
        return json.loads(raw.read_text(encoding="utf-8"))

    raise FileNotFoundError(f"No records found in {project_dir}")


def main():
    parser = argparse.ArgumentParser(
        description="Design Review Workflow - Quality Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--project-dir", type=str, required=True,
        help="Path to project directory"
    )
    parser.add_argument(
        "--download-oa", action="store_true", default=False,
        help="Download OA PDFs"
    )
    parser.add_argument(
        "--email", type=str, default="",
        help="Unpaywall email"
    )

    args = parser.parse_args()
    logger = setup_logging("INFO")

    project_dir = Path(args.project_dir)
    if not project_dir.exists():
        print(f"ERROR: Project directory not found: {project_dir}")
        sys.exit(1)

    print()
    print("=" * 60)
    print("  Design Review Workflow - QUALITY LAYER")
    print("=" * 60)
    print(f"  Project: {project_dir.name}")
    print("=" * 60)
    print()

    # Load records
    print("Loading records...")
    records = load_records(project_dir)
    print(f"Loaded {len(records)} records")

    # Step 7: Relevance scoring
    print("Step 7: Scoring relevance...")
    scorer = RelevanceScorer()
    records = scorer.score_all(records)
    scorer.generate_report(project_dir)
    scorer.save_results(records, project_dir)
    print(f"  Relevance: {scorer.stats['high']} high / {scorer.stats['medium']} medium "
          f"/ {scorer.stats['low']} low / {scorer.stats['exclude_candidate']} exclude")

    # Step 8: Classification
    print("Step 8: Classifying themes/methods/theories...")
    classifier = Classifier()
    records = classifier.classify_all(records)
    classifier.generate_report(project_dir)
    classifier.build_classification_matrix(records, project_dir)
    print(f"  Themes: {classifier.stats['theme_classified']}, "
          f"Methods: {classifier.stats['method_classified']}, "
          f"Theories: {classifier.stats['theory_classified']}")

    # Step 9: PRISMA flow
    print("Step 9: Building PRISMA flow...")
    prisma = PRISMABuilder()
    prisma.build_prisma(records, project_dir)
    print(f"  PRISMA final candidates: {prisma.stats.get('final_candidates', 0)}")

    # Step 10: Visualizations
    print("Step 10: Generating charts and statistics...")
    viz = Visualizer()
    paths = viz.generate_all(records, project_dir)
    print(f"  Generated {len(paths)} visualization outputs")

    # Step 11: Data Quality Audit (v0.3.1)
    print("Step 11: Running data quality audit...")
    auditor = DataQualityAuditor()
    audit_report = auditor.audit(records)
    audit_dir = project_dir / "06_analysis"
    auditor.save_report(audit_report, audit_dir)
    auditor.save_xlsx(audit_report, audit_dir)
    print(f"  Quality score: {audit_report.get('overall_quality_score', '?')}")

    # Step 12: Candidate Pools (v0.3.1)
    print("Step 12: Building candidate pools...")
    pool_builder = CandidatePoolBuilder()
    pool_builder.build_pools(records)
    pools_dir = project_dir / "07_candidate_pools"
    pool_paths = pool_builder.save_pools(pools_dir)
    print(f"  Final: {pool_builder.stats.get('final_pool', 0)}, "
          f"AI Reading: {pool_builder.stats.get('ai_reading_total', 0)}, "
          f"Manual: {pool_builder.stats.get('manual_review', 0)}, "
          f"Excluded: {pool_builder.stats.get('excluded', 0)}")

    # Optional: OA PDF download
    if args.download_oa:
        print("Downloading OA PDFs...")
        finder = PDFFinder()
        finder.check_oa_status(records)
        pdf_dir = project_dir / "04_pdfs" / "oa_downloads"
        stats = finder.download_oa_pdfs(records, pdf_dir)
        print(f"  Downloaded {stats['succeeded']} PDFs")

    print()
    print("=" * 60)
    print("  QUALITY LAYER COMPLETE (v0.3.2)")
    print("=" * 60)
    print(f"  Project: {project_dir}")
    print(f"  Literature matrix: 06_analysis/literature_matrix.xlsx")
    print(f"  PRISMA: 06_analysis/prisma_flow.svg")
    print(f"  Charts: 06_analysis/figures/")
    print(f"  Stats: 06_analysis/descriptive_statistics.xlsx")
    print(f"  Data audit: 06_analysis/data_quality_audit_report.md")
    print(f"  Candidate pools: 07_candidate_pools/")
    print(f"  v0.4 manifest: 07_candidate_pools/v0.4_ai_reading_input_manifest.md")
    print("=" * 60)


if __name__ == "__main__":
    main()
