#!/usr/bin/env python3
"""
Run AI Reading pipeline for a Design Review project.

Usage:
    # Prompt export mode (no API key needed)
    python scripts/run_ai_reading.py --project "projects/20260627_235158_Generative_AI_in_Design_Education" --mode prompt_export --max-records 50

    # With specific batch size
    python scripts/run_ai_reading.py --project "projects/20260627_235158_Generative_AI_in_Design_Education" --batch-size 5

Produces:
  10_ai_reading/
  ├── reading_cards/          (blank card templates)
  ├── reading_cards_json/     (blank card JSONs)
  ├── prompt_batches/         (AI prompts for manual copy)
  ├── ai_outputs/             (directory to paste AI responses)
  ├── synthesis_matrices/     (scaffold matrices)
  ├── revised_outline/        (evidence-based outline)
  ├── writing_prompts/        (section writing prompts)
  └── summary_reports/        (v0.4 summary report)
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.ai_reading_manager import AIReadingManager
from src.utils import setup_logging


def main():
    parser = argparse.ArgumentParser(
        description="Design Review Workflow v0.4.0 - AI Reading Layer",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--project", type=str, required=True,
        help="Path to project directory",
    )
    parser.add_argument(
        "--mode", type=str, default="prompt_export",
        choices=["prompt_export", "api"],
        help="AI mode: prompt_export (default) or api",
    )
    parser.add_argument(
        "--max-records", type=int, default=50,
        help="Maximum records to process (default: 50)",
    )
    parser.add_argument(
        "--batch-size", type=int, default=5,
        help="Records per batch prompt (default: 5)",
    )

    args = parser.parse_args()
    logger = setup_logging("INFO")

    project_dir = Path(args.project)
    if not project_dir.exists():
        print(f"ERROR: Project directory not found: {project_dir}")
        sys.exit(1)

    print()
    print("=" * 60)
    print("  Design Review Workflow v0.4.0 - AI READING LAYER")
    print("=" * 60)
    print(f"  Project: {project_dir.name}")
    print(f"  Mode: {args.mode}")
    print(f"  Max records: {args.max_records}")
    print(f"  Batch size: {args.batch_size}")
    print("=" * 60)
    print()

    # Run pipeline
    manager = AIReadingManager(project_dir, mode=args.mode)
    stats = manager.run(max_records=args.max_records, batch_size=args.batch_size)

    # Print summary
    print()
    print("=" * 60)
    print("  v0.4.0 AI READING LAYER — COMPLETE")
    print("=" * 60)
    print(f"  Records processed: {stats['total_records']}")
    print(f"  Card templates: {stats['cards_generated']}")
    print(f"  Batch prompts: {stats['batch_count']}")
    print(f"  Synthesis matrices: {len(stats['synthesis_matrices'])}")
    print(f"  Writing prompts: {stats['writing_prompts']}")
    print()
    print(f"  Summary report: {stats['summary_report']}")
    print()
    print("  Next steps:")
    print("  1. Copy batch prompts from 10_ai_reading/prompt_batches/ to Claude/DeepSeek")
    print("  2. Paste AI JSON responses into 10_ai_reading/ai_outputs/")
    print("  3. Run: python scripts/import_ai_reading_outputs.py --project \"projects/XXX\"")
    print("=" * 60)


if __name__ == "__main__":
    main()
