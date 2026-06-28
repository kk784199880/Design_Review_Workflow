#!/usr/bin/env python3
"""
v0.4.1 Import AI-generated reading card outputs back into the project.

Usage:
    python scripts/import_ai_reading_outputs.py --project "projects/20260627_Generative_AI_in_Design_Education"
    python scripts/import_ai_reading_outputs.py --project "projects/XXX" --input-folder "10_ai_reading/ai_outputs"
    python scripts/import_ai_reading_outputs.py --project "projects/XXX" --mock  (generates mock data for testing)

What it does:
  1. Reads AI JSON outputs from 10_ai_reading/ai_outputs/
  2. Validates each card against source records
  3. Normalizes AI output to internal card schema (v0.4.1 structured format)
  4. Regenerates reading cards (MD + JSON)
  5. Rebuilds 7 synthesis matrices with populated data
  6. Regenerates revised outline (EN + CN + evidence map)
  7. Regenerates section writing prompts
  8. Runs validation
  9. Produces v0.4.1 summary report
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd

from src.literature_card_builder import LiteratureCardBuilder
from src.synthesis_matrix_builder import SynthesisMatrixBuilder
from src.review_outline_refiner import ReviewOutlineRefiner
from src.section_prompt_generator import SectionPromptGenerator
from src.ai_output_validator import AIOutputValidator
from src.utils import setup_logging


def load_source_records(project_dir: Path) -> List[Dict[str, Any]]:
    """Load source records from ai_reading_pool.xlsx."""
    pool_path = project_dir / "07_candidate_pools" / "ai_reading_pool.xlsx"
    if not pool_path.exists():
        raise FileNotFoundError(f"AI reading pool not found: {pool_path}")
    df = pd.read_excel(pool_path)
    return df.to_dict(orient="records")


def load_ai_outputs(ai_outputs_dir: Path) -> Dict[int, Dict[str, Any]]:
    """Load all AI JSON output files from directory.

    Returns:
        Dict mapping batch_id to parsed JSON
    """
    outputs = {}
    if not ai_outputs_dir.exists():
        return outputs

    for json_file in sorted(ai_outputs_dir.glob("batch_*_output.json")):
        try:
            batch_id = int(json_file.stem.split("_")[1])
            data = json.loads(json_file.read_text(encoding="utf-8"))
            outputs[batch_id] = data
        except Exception as e:
            print(f"  WARNING: Failed to parse {json_file.name}: {e}")

    return outputs


def normalize_v041_card(ai_card: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize a v0.4.1 AI output card to internal card schema.

    v0.4.1 uses structured arrays for findings/limitations/contributions.
    This function flattens them for the internal card builder.
    """
    card = {}

    # Identity fields (copy exactly)
    card["literature_id"] = ai_card.get("literature_id", "")
    card["title"] = ai_card.get("title", "")
    card["authors"] = ai_card.get("authors", "")
    card["year"] = ai_card.get("year", "")
    card["journal"] = ai_card.get("journal_or_venue", "")
    card["doi"] = ai_card.get("doi", "")

    # Reading mode
    card["ai_reading_mode"] = ai_card.get("ai_reading_mode", "abstract_only")

    # Analysis fields
    card["research_object"] = ai_card.get("research_object", "")
    card["research_problem"] = ai_card.get("research_problem", "")
    card["design_field"] = ai_card.get("design_field", "")
    card["theory_framework"] = ai_card.get("theory_framework", "")
    card["method"] = ai_card.get("research_method", "")
    card["sample_data"] = ai_card.get("sample_data", "")
    card["analysis_procedure"] = ai_card.get("analysis_procedure", "")

    # Key concepts
    kc = ai_card.get("key_concepts", [])
    card["key_concepts"] = "; ".join(kc) if isinstance(kc, list) else str(kc) if kc else ""

    # Findings (structured -> flat)
    findings_raw = ai_card.get("main_findings", [])
    if isinstance(findings_raw, list) and findings_raw:
        card["main_findings"] = [
            f.get("finding", str(f)) if isinstance(f, dict) else str(f)
            for f in findings_raw
        ]
    else:
        card["main_findings"] = []

    # Limitations (structured -> flat)
    limits_raw = ai_card.get("limitations", [])
    stated = [l.get("limitation", "") for l in limits_raw
              if isinstance(l, dict) and l.get("evidence_basis") == "author_stated"]
    inferred = [l.get("limitation", "") for l in limits_raw
                if isinstance(l, dict) and l.get("evidence_basis") in ("inferred", "metadata_only")]
    card["stated_limitations"] = "; ".join(stated) if stated else ""
    card["inferred_limitations"] = "; ".join(inferred) if inferred else ""
    card["evidence_limitations"] = ""

    # Contributions (structured -> flat)
    contribs_raw = ai_card.get("design_research_contribution", [])
    card["design_education_contribution"] = ""
    card["design_practice_contribution"] = ""
    card["design_methodology_contribution"] = ""
    card["ai_hci_creativity_contribution"] = ""
    if isinstance(contribs_raw, list):
        for c in contribs_raw:
            if isinstance(c, dict):
                ct = c.get("contribution_type", "")
                txt = c.get("contribution", "")
                if "design_education" in ct:
                    card["design_education_contribution"] = txt
                elif "design_practice" in ct:
                    card["design_practice_contribution"] = txt
                elif "design_methodology" in ct:
                    card["design_methodology_contribution"] = txt
                elif ct in ("AI_HCI", "creativity"):
                    existing = card.get("ai_hci_creativity_contribution", "") or ""
                    card["ai_hci_creativity_contribution"] = (existing + "; " + txt).strip("; ")

    # Review mapping
    card["review_theme"] = ai_card.get("review_theme", "")
    card["section_support"] = ai_card.get("section_support", [])

    # Claims -> synthesis_notes
    claims_raw = ai_card.get("possible_claims", [])
    if isinstance(claims_raw, list) and claims_raw:
        card["synthesis_notes"] = "; ".join([
            cl.get("claim", "") for cl in claims_raw if isinstance(cl, dict) and cl.get("claim")
        ])
    else:
        card["synthesis_notes"] = ""

    # Manual check
    manual_items = ai_card.get("manual_check_items", [])
    card["needs_manual_check"] = bool(manual_items) or ai_card.get("needs_manual_check", False)
    card["confidence"] = ai_card.get("confidence", "medium")

    # Defaults for fields not in AI output
    card["source_database"] = ""
    card["citation_count"] = 0
    card["open_access_status"] = ""
    card["pdf_status"] = ""
    card["data_mode"] = "REAL"
    card["relevance_type"] = ""
    card["theory_usage"] = ""
    card["evidence_type"] = ""
    card["core_supporting_marginal"] = ""
    card["source_fields_used"] = []
    card["pdf_used"] = False
    card["abstract_used"] = True
    card["ai_confidence"] = card.get("confidence", "")

    return card


def validate_and_merge_cards(
    ai_outputs: Dict[int, Dict[str, Any]],
    blank_cards: List[Dict[str, Any]],
    source_records: List[Dict[str, Any]],
    logger,
) -> List[Dict[str, Any]]:
    """Validate AI outputs, normalize v0.4.1 cards, and populate."""
    card_builder = LiteratureCardBuilder()
    validator = AIOutputValidator()

    # Collect all AI cards from all batches, normalizing to internal schema
    ai_cards = []
    for batch_id, output in sorted(ai_outputs.items()):
        cards = output.get("literature_cards", [])
        normalized = [normalize_v041_card(c) for c in cards]
        ai_cards.extend(normalized)
        logger.info(f"  Batch {batch_id:03d}: {len(normalized)} cards (v0.4.1 schema)")

    logger.info(f"  Total AI cards loaded: {len(ai_cards)}")

    # Build lookup by literature_id
    ai_lookup = {}
    for c in ai_cards:
        lid = c.get("literature_id", "")
        if lid:
            ai_lookup[lid] = c

    # Populate blank cards with normalized AI data
    populated = []
    for i, blank in enumerate(blank_cards):
        lid = blank.get("literature_id", "")
        ai_data = ai_lookup.get(lid, {})

        if ai_data:
            populated_card = card_builder.populate_card_from_ai(blank, ai_data)
        else:
            populated_card = blank
            populated_card["needs_manual_check"] = True

        # Validate
        src = source_records[i] if i < len(source_records) else {}
        validator.validate_card(populated_card, src, i + 1)

        populated.append(populated_card)

    return populated


def generate_mock_cards(source_records: List[Dict[str, Any]]) -> Dict[int, Dict[str, Any]]:
    """Generate mock AI outputs in v0.4.1 structured schema for testing."""
    all_cards = []

    for i, rec in enumerate(source_records):
        lid = LiteratureCardBuilder._make_literature_id(rec, i + 1)
        card = {
            "literature_id": lid,
            "title": rec.get("title", ""),
            "authors": rec.get("authors", ""),
            "year": str(rec.get("year", "")),
            "journal_or_venue": rec.get("journal", ""),
            "doi": str(rec.get("doi", "")),
            "ai_reading_mode": "abstract_only",
            "research_object": f"Design education practice in the context of generative AI",
            "research_problem": f"How to integrate AI tools effectively in design pedagogy",
            "design_field": "Design Education",
            "theory_framework": rec.get("Theory_Framework", "Constructivism"),
            "key_concepts": ["generative AI", "design pedagogy", "human-AI collaboration"],
            "research_method": rec.get("Research_Method", "Mixed Methods"),
            "sample_data": f"Sample: {20 + i*3} participants from design programs",
            "analysis_procedure": "Thematic analysis / content analysis of qualitative data",
            "main_findings": [
                {"finding": "GAI tools enhance ideation fluency in design tasks", "evidence_basis": "abstract", "confidence": "medium"},
                {"finding": "Students report mixed attitudes toward AI integration", "evidence_basis": "abstract", "confidence": "medium"},
                {"finding": "Integration challenges exist in studio-based settings", "evidence_basis": "abstract", "confidence": "low"},
            ],
            "limitations": [
                {"limitation": "Small sample size from single institution", "evidence_basis": "author_stated", "confidence": "high"},
                {"limitation": "Limited generalizability beyond Western context", "evidence_basis": "inferred", "confidence": "medium"},
            ],
            "design_research_contribution": [
                {"contribution": "Framework for GAI integration in design curriculum", "contribution_type": "design_education", "confidence": "medium"},
                {"contribution": "Evidence on AI impact on creative workflow", "contribution_type": "design_practice", "confidence": "medium"},
            ],
            "review_theme": rec.get("Review_Theme", "Pedagogy and Curriculum"),
            "section_support": ["Thematic Synthesis", "Research Gaps"],
            "possible_claims": [
                {"claim": "AI tools can support creative ideation in design education", "can_support_section": "Thematic Synthesis", "confidence": "medium"},
            ],
            "manual_check_items": [],
            "confidence": "medium",
            "needs_manual_check": False,
        }
        all_cards.append(card)

    # Split into batches of 5
    batches = {}
    for batch_idx in range(0, len(all_cards), 5):
        batch_num = (batch_idx // 5) + 1
        batches[batch_num] = {
            "batch_id": f"batch_{batch_num:03d}",
            "source_project": "20260627_Generative_AI_in_Design_Education",
            "reading_mode": "abstract_only",
            "literature_cards": all_cards[batch_idx:batch_idx + 5],
        }

    return batches


def main():
    parser = argparse.ArgumentParser(
        description="Design Review Workflow v0.4.0 - Import AI Reading Outputs",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--project", type=str, required=True,
        help="Path to project directory",
    )
    parser.add_argument(
        "--input-folder", type=str, default="",
        help="Custom AI outputs folder (default: 10_ai_reading/ai_outputs/ in project)",
    )
    parser.add_argument(
        "--mock", action="store_true",
        help="Generate mock AI outputs for testing the pipeline",
    )

    args = parser.parse_args()
    logger = setup_logging("INFO")

    project_dir = Path(args.project)
    if not project_dir.exists():
        print(f"ERROR: Project directory not found: {project_dir}")
        sys.exit(1)

    ai_dir = project_dir / "10_ai_reading"
    ai_outputs_dir = (
        Path(args.input_folder) if args.input_folder
        else ai_dir / "ai_outputs"
    )

    print()
    print("=" * 60)
    print("  Design Review Workflow v0.4.1 - IMPORT AI OUTPUTS")
    print("=" * 60)
    print(f"  Project: {project_dir.name}")
    print(f"  AI outputs: {ai_outputs_dir}")
    print(f"  Mock mode: {args.mock}")
    print("=" * 60)
    print()

    # Step 1: Load source records
    print("Step 1/9: Loading source records...")
    source_records = load_source_records(project_dir)
    print(f"  Loaded {len(source_records)} source records")

    # Step 2: Load or generate AI outputs
    print("Step 2/9: Loading AI outputs...")
    if args.mock:
        ai_outputs = generate_mock_cards(source_records)
        print(f"  Generated mock data: {sum(len(v['literature_cards']) for v in ai_outputs.values())} cards in {len(ai_outputs)} batches")
    else:
        ai_outputs = load_ai_outputs(ai_outputs_dir)
        if not ai_outputs:
            print("  No AI outputs found. Use --mock to test with mock data.")
            print("  Or paste AI responses into: " + str(ai_outputs_dir))
            sys.exit(1)
        print(f"  Loaded {len(ai_outputs)} batch outputs")

    # Step 3: Load blank cards
    print("Step 3/9: Loading blank card templates...")
    card_builder = LiteratureCardBuilder()
    blank_cards = card_builder.build_blank_cards(source_records)
    print(f"  {len(blank_cards)} blank cards")

    # Step 4: Validate and merge
    print("Step 4/9: Validating and merging AI outputs...")
    populated_cards = validate_and_merge_cards(
        ai_outputs, blank_cards, source_records, logger
    )
    print(f"  {len(populated_cards)} populated cards")

    # Step 5: Save populated cards
    print("Step 5/9: Saving populated reading cards...")
    card_paths = card_builder.save_all_cards(populated_cards, project_dir)
    print(f"  Saved {len(card_paths['md'])} MD + {len(card_paths['json'])} JSON cards")

    # Step 6: Build synthesis matrices
    print("Step 6/9: Building synthesis matrices...")
    matrix_builder = SynthesisMatrixBuilder()
    matrix_paths = matrix_builder.build_all(
        populated_cards,
        ai_dir / "synthesis_matrices",
    )
    for name, path in matrix_paths.items():
        print(f"  {name}: {path}")

    # Step 7: Generate revised outline
    print("Step 7/9: Generating revised outline...")
    refiner = ReviewOutlineRefiner()
    outline_dir = ai_dir / "revised_outline"
    en_path = refiner.generate_outline_en(populated_cards, outline_dir)
    cn_path = refiner.generate_outline_cn(populated_cards, outline_dir)
    ev_path = refiner.generate_section_evidence_map(populated_cards, outline_dir)
    print(f"  EN: {en_path}")
    print(f"  CN: {cn_path}")
    print(f"  Evidence map: {ev_path}")

    # Step 8: Generate writing prompts
    print("Step 8/9: Generating section writing prompts...")
    outline = refiner.DEFAULT_OUTLINE_EN
    outline = refiner.assign_literature_to_sections(outline, populated_cards)
    evidence_map_df = pd.read_excel(ev_path)
    evidence_map = evidence_map_df.to_dict(orient="records")

    prompt_gen = SectionPromptGenerator()
    prompt_paths = prompt_gen.generate_all_prompts(
        outline, evidence_map, populated_cards,
        ai_dir / "writing_prompts",
    )
    print(f"  {len(prompt_paths)} section prompts generated")

    # Step 9: Save validation report
    print("Step 9/9: Saving validation report...")
    validator = AIOutputValidator()
    validator.validate_all(populated_cards, source_records)

    report_dir = ai_dir / "summary_reports"
    report_dir.mkdir(parents=True, exist_ok=True)
    val_xlsx, val_md = validator.save_report(report_dir)
    print(f"  Validation XLSX: {val_xlsx}")
    print(f"  Validation MD: {val_md}")

    # Summary
    print()
    print("=" * 60)
    print("  IMPORT COMPLETE")
    print("=" * 60)
    print(f"  Cards populated: {len(populated_cards)}")
    print(f"  Validation: {validator.stats['passed']} pass / "
          f"{validator.stats['warnings']} warn / "
          f"{validator.stats['failed']} fail")
    print(f"  Synthesis matrices: {len(matrix_paths)}")
    print(f"  Writing prompts: {len(prompt_paths)}")
    print()
    print(f"  Reports:")
    print(f"    {val_md}")
    print(f"    {report_dir / 'v0.4_ai_reading_report.md'}")
    print("=" * 60)


if __name__ == "__main__":
    main()
