#!/usr/bin/env python3
"""
Import local metadata files into an existing Design Review Workflow project.

Usage:
    python scripts/import_local_metadata.py <project_dir> <import_file>

Supports: Excel (.xlsx), CSV, BibTeX (.bib), RIS (.ris), JSON

Example:
    python scripts/import_local_metadata.py projects/20260627_My_Project/ data/cnki_export.xlsx
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.metadata_fetcher import MetadataFetcher
from src.deduplicator import Deduplicator
from src.utils import setup_logging, save_json


def main():
    if len(sys.argv) < 3:
        print("Usage: python import_local_metadata.py <project_dir> <import_file>")
        print()
        print("Supported formats: .xlsx, .csv, .bib, .ris, .json")
        print()
        print("Example:")
        print("  python scripts/import_local_metadata.py projects/20260627_MyProject/ data/cnki_export.xlsx")
        sys.exit(1)

    project_dir = Path(sys.argv[1])
    import_file = Path(sys.argv[2])

    if not project_dir.exists():
        print(f"Error: Project directory not found: {project_dir}")
        sys.exit(1)

    if not import_file.exists():
        print(f"Error: Import file not found: {import_file}")
        sys.exit(1)

    logger = setup_logging("INFO")
    logger.info(f"Importing {import_file} into {project_dir}")

    # Import
    fetcher = MetadataFetcher()
    records = fetcher.import_local(import_file)

    if not records:
        print("No records imported. Check file format and content.")
        sys.exit(1)

    print(f"\nImported {len(records)} records from {import_file.name}")

    # Save raw import
    raw_dir = project_dir / "02_metadata_raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    output_name = f"local_import_{import_file.stem}.json"
    save_json(records, raw_dir / output_name, logger)

    # Check for integration with existing data
    cleaned_raw_path = project_dir / "03_metadata_cleaned" / "all_literature_cleaned.xlsx"
    if cleaned_raw_path.exists():
        print(f"\nExisting cleaned data found at: {cleaned_raw_path}")
        print("To merge with existing records, use the full workflow:")
        print(f"  python scripts/init_project.py  (or re-run with appropriate config)")
    else:
        # Deduplicate and save
        dedup = Deduplicator()
        cleaned = dedup.clean_records(records)
        unique, duplicates, report = dedup.deduplicate(cleaned)
        dedup.save_results(project_dir, unique, duplicates)
        print(f"\nDeduplication complete: {len(unique)} unique, {len(duplicates)} duplicates removed")
        print(f"Results saved to: {project_dir}/03_metadata_cleaned/")

    print("\nImport complete!")
    print(f"Raw data: {raw_dir / output_name}")


if __name__ == "__main__":
    main()
