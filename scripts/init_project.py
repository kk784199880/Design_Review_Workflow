#!/usr/bin/env python3
"""
Initialize a new Design Review Workflow project.

Usage:
    python scripts/init_project.py

This script interactively asks for project configuration,
then creates a new review project with full folder structure.
"""

import sys
from pathlib import Path

# Add parent directory to path so we can import src
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.main import DesignReviewWorkflow
from src.config_loader import get_config
from src.utils import setup_logging


def interactive_config() -> dict:
    """Interactively collect project configuration from user."""
    print("\n" + "=" * 60)
    print("  Design Review Workflow - New Project Setup")
    print("=" * 60 + "\n")

    config = {}

    # Topic
    topic = input("1. Research topic: ").strip()
    while not topic:
        print("   (required)")
        topic = input("1. Research topic: ").strip()
    config["topic"] = topic

    # Language
    print("\n2. Target language:")
    print("   1) English")
    print("   2) Chinese")
    print("   3) Bilingual")
    lang_choice = input("   Choice (1-3) [1]: ").strip()
    lang_map = {"1": "English", "2": "Chinese", "3": "Bilingual", "": "English"}
    config["language"] = lang_map.get(lang_choice, "English")

    # Review type
    print("\n3. Review type:")
    print("   1) Scoping Review")
    print("   2) Systematic Review")
    print("   3) Bibliometric Review")
    print("   4) Narrative Review")
    type_choice = input("   Choice (1-4) [1]: ").strip()
    type_map = {
        "1": "Scoping Review",
        "2": "Systematic Review",
        "3": "Bibliometric Review",
        "4": "Narrative Review",
        "": "Scoping Review",
    }
    config["review_type"] = type_map.get(type_choice, "Scoping Review")

    # Time range
    print("\n4. Time range:")
    start = input("   Start year [2015]: ").strip()
    config.setdefault("time_range", {})
    config["time_range"]["start"] = int(start) if start else 2015

    end = input("   End year [2026]: ").strip()
    config["time_range"]["end"] = int(end) if end else 2026

    # Databases
    print("\n5. Databases to query:")
    print("   1) OpenAlex [Y]")
    print("   2) Crossref [Y]")
    print("   3) Semantic Scholar [Y]")
    print("   4) Use sample data instead [N]")
    db_choice = input("   Enter numbers of databases to DISABLE (e.g. '2,3') or press Enter: ").strip()

    databases = ["OpenAlex", "Crossref", "Semantic Scholar", "Unpaywall"]
    if db_choice:
        to_remove = set(int(x) for x in db_choice.split(",") if x.strip().isdigit())
        if 1 in to_remove: databases.remove("OpenAlex")
        if 2 in to_remove: databases.remove("Crossref")
        if 3 in to_remove: databases.remove("Semantic Scholar")
    config["databases"] = databases

    # Chinese template
    print("\n6. Generate Chinese writing template?")
    cn = input("   (y/n) [n]: ").strip().lower()
    config["generate_cn_template"] = cn in ("y", "yes")

    # English template
    print("\n7. Generate English writing template?")
    en = input("   (y/n) [y]: ").strip().lower()
    config["generate_en_template"] = en not in ("n", "no")

    # AI model
    print("\n8. AI backend for prompts:")
    print("   1) Local export (no API key needed)")
    print("   2) Claude API")
    print("   3) DeepSeek API")
    print("   4) OpenAI-compatible API")
    ai_choice = input("   Choice (1-4) [1]: ").strip()
    ai_map = {"1": "local", "2": "claude", "3": "deepseek", "4": "openai", "": "local"}
    config["ai_model"] = ai_map.get(ai_choice, "local")

    # Confirm
    print("\n" + "-" * 60)
    print(" Project Configuration Summary")
    print("-" * 60)
    for k, v in config.items():
        print(f"  {k}: {v}")
    print("-" * 60)

    confirm = input("\nCreate project? (y/n) [y]: ").strip().lower()
    if confirm in ("n", "no"):
        print("Cancelled.")
        sys.exit(0)

    return config


def main():
    """Run interactive project initialization."""
    config = interactive_config()

    # Check if we should use sample data
    use_sample = "Local_Import" in config.get("databases", []) or not any(
        db in config.get("databases", []) for db in ["OpenAlex", "Crossref", "Semantic Scholar"]
    )

    if use_sample and config["databases"] == ["Unpaywall"]:
        print("\nWarning: No search databases selected. Using sample data for demonstration.")
        use_sample = True

    wf = DesignReviewWorkflow()
    project_dir = wf.run(config, use_sample_data=use_sample)

    print("\n" + "=" * 60)
    print("  Project created successfully!")
    print(f"  Path: {project_dir}")
    print("=" * 60)
    print("\nNext steps:")
    print(f"  1. Review search strategy: {project_dir}/00_project_config/search_strategy.md")
    print(f"  2. Screen candidates: {project_dir}/03_metadata_cleaned/screening_candidates.xlsx")
    print(f"  3. Fill reading cards: {project_dir}/05_reading_cards/")
    print(f"  4. Analyze in matrix: {project_dir}/06_analysis/literature_matrix.xlsx")
    print(f"  5. Write review: {project_dir}/07_writing/")
    print()

    return project_dir


if __name__ == "__main__":
    main()
