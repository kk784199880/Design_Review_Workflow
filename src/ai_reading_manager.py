"""
AI Reading Manager for v0.4.0 AI Reading Layer.
Orchestrates the entire AI reading pipeline:
  1. Load and validate ai_reading_pool
  2. Build literature cards (blank or AI-populated)
  3. Generate synthesis matrices
  4. Refine review outline
  5. Generate section writing prompts
  6. Validate AI outputs
  7. Produce summary report
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd


class AIReadingManager:
    """Orchestrates the v0.4.0 AI Reading Layer pipeline."""

    # Expected columns in ai_reading_pool.xlsx
    REQUIRED_COLUMNS = [
        "title", "year", "doi", "data_mode", "pool",
        "ai_reading_priority", "ai_reading_quality_score",
    ]

    def __init__(self, project_dir: Path, mode: str = "prompt_export"):
        """Initialize AI Reading Manager.

        Args:
            project_dir: Path to project directory
            mode: 'prompt_export' or 'api'
        """
        self.project_dir = Path(project_dir)
        self.mode = mode
        self.logger = logging.getLogger("DesignReview.AIReadingManager")

        # Lazy-loaded modules
        self._card_builder = None
        self._matrix_builder = None
        self._outline_refiner = None
        self._prompt_generator = None
        self._validator = None

        # Pipeline state
        self.records: List[Dict[str, Any]] = []
        self.cards: List[Dict[str, Any]] = []
        self.stats: Dict[str, Any] = {}

    # ------------------------------------------------------------------
    # Properties (lazy load)
    # ------------------------------------------------------------------

    @property
    def card_builder(self):
        if self._card_builder is None:
            from .literature_card_builder import LiteratureCardBuilder
            self._card_builder = LiteratureCardBuilder()
        return self._card_builder

    @property
    def matrix_builder(self):
        if self._matrix_builder is None:
            from .synthesis_matrix_builder import SynthesisMatrixBuilder
            self._matrix_builder = SynthesisMatrixBuilder()
        return self._matrix_builder

    @property
    def outline_refiner(self):
        if self._outline_refiner is None:
            from .review_outline_refiner import ReviewOutlineRefiner
            self._outline_refiner = ReviewOutlineRefiner()
        return self._outline_refiner

    @property
    def prompt_generator(self):
        if self._prompt_generator is None:
            from .section_prompt_generator import SectionPromptGenerator
            self._prompt_generator = SectionPromptGenerator()
        return self._prompt_generator

    @property
    def validator(self):
        if self._validator is None:
            from .ai_output_validator import AIOutputValidator
            self._validator = AIOutputValidator()
        return self._validator

    # ------------------------------------------------------------------
    # Pipeline
    # ------------------------------------------------------------------

    def run(self, max_records: int = 50, batch_size: int = 5) -> Dict[str, Any]:
        """Run the complete AI reading pipeline.

        Args:
            max_records: Maximum records to process
            batch_size: Records per batch prompt

        Returns:
            Pipeline stats dict
        """
        self.logger.info("=" * 60)
        self.logger.info("  v0.4.0 AI Reading Layer Pipeline")
        self.logger.info("=" * 60)

        # Step 1: Load and validate
        self.logger.info("Step 1/10: Loading ai_reading_pool...")
        self.records = self._load_ai_reading_pool(max_records)
        self._validate_input()

        # Step 2: Build card templates
        self.logger.info("Step 2/10: Building literature card templates...")
        self.cards = self.card_builder.build_blank_cards(self.records)

        # v0.4.5: Compute reading level distribution
        reading_levels = self._compute_reading_levels(self.cards)

        # Step 3: Build batch prompts
        self.logger.info("Step 3/10: Generating batch prompts...")
        batch_prompts = self._generate_batch_prompts(batch_size)

        # Step 4: Export prompts or call API
        self.logger.info("Step 4/10: Exporting prompts / calling API...")
        if self.mode == "prompt_export":
            self._export_prompt_batches(batch_prompts)
        else:
            self.logger.warning("API mode not implemented — using prompt_export fallback")
            self._export_prompt_batches(batch_prompts)

        # Step 5: Save blank card templates
        self.logger.info("Step 5/10: Saving blank card templates...")
        card_paths = self.card_builder.save_all_cards(self.cards, self.project_dir)

        # Step 6: Generate synthesis matrices (from blank cards)
        self.logger.info("Step 6/10: Building synthesis matrices...")
        matrix_paths = self.matrix_builder.build_all(
            self.cards,
            self.project_dir / "10_ai_reading" / "synthesis_matrices",
        )

        # Step 7: Generate revised outline
        self.logger.info("Step 7/10: Generating revised outline...")
        outline_dir = self.project_dir / "10_ai_reading" / "revised_outline"
        outline_path_en = self.outline_refiner.generate_outline_en(self.cards, outline_dir)
        outline_path_cn = self.outline_refiner.generate_outline_cn(self.cards, outline_dir)
        evidence_map_path = self.outline_refiner.generate_section_evidence_map(
            self.cards, outline_dir
        )

        # Step 8: Generate section writing prompts
        self.logger.info("Step 8/10: Generating section writing prompts...")
        outline = self.outline_refiner.DEFAULT_OUTLINE_EN
        outline = self.outline_refiner.assign_literature_to_sections(outline, self.cards)

        import pandas as pd
        evidence_map_df = pd.read_excel(evidence_map_path)
        evidence_map = evidence_map_df.to_dict(orient="records")

        prompt_paths = self.prompt_generator.generate_all_prompts(
            outline, evidence_map, self.cards,
            self.project_dir / "10_ai_reading" / "writing_prompts",
        )

        # Step 9: Create README for AI outputs
        self.logger.info("Step 9/10: Creating AI output directory...")
        self._create_ai_outputs_readme()

        # Step 10: Save summary report
        self.logger.info("Step 10/10: Saving summary report...")
        summary_path = self._save_summary_report(
            card_paths, matrix_paths, batch_prompts,
            outline_path_en, outline_path_cn, evidence_map_path, prompt_paths,
            reading_levels,
        )

        self.stats = {
            "project_topic": "Generative AI in Design Education",
            "mode": self.mode,
            "total_records": len(self.records),
            "cards_generated": len(self.cards),
            "batch_count": len(batch_prompts),
            "batch_size": batch_size,
            "synthesis_matrices": list(matrix_paths.keys()),
            "outline_en": str(outline_path_en),
            "outline_cn": str(outline_path_cn),
            "evidence_map": str(evidence_map_path),
            "writing_prompts": len(prompt_paths),
            "summary_report": str(summary_path),
            "timestamp": datetime.now().isoformat(),
            # v0.4.5: Reading level distribution
            "reading_levels": reading_levels,
        }

        self.logger.info("=" * 60)
        self.logger.info("  v0.4.0 AI Reading Layer — Pipeline Complete")
        self.logger.info("=" * 60)
        return self.stats

    # ------------------------------------------------------------------
    # Step implementations
    # ------------------------------------------------------------------

    def _load_ai_reading_pool(self, max_records: int) -> List[Dict[str, Any]]:
        """Load and validate the ai_reading_pool.xlsx file."""
        pool_path = self.project_dir / "07_candidate_pools" / "ai_reading_pool.xlsx"

        if not pool_path.exists():
            raise FileNotFoundError(
                f"AI reading pool not found: {pool_path}\n"
                "Run the candidate pool builder first."
            )

        df = pd.read_excel(pool_path)
        records = df.to_dict(orient="records")

        self.logger.info(f"Loaded {len(records)} records from {pool_path}")

        if len(records) > max_records:
            records = records[:max_records]
            self.logger.info(f"Capped at {max_records} records")

        return records

    def _validate_input(self):
        """Validate the input records."""
        issues = []

        for i, r in enumerate(self.records):
            # Check data mode
            if r.get("data_mode", "") != "REAL":
                issues.append(f"Record {i+1}: data_mode={r.get('data_mode')} (expected REAL)")

            # Check dedup
            if r.get("dedup_level", 0) > 0:
                issues.append(f"Record {i+1}: dedup_level={r.get('dedup_level')} (should be 0)")

            # Check required fields
            for col in self.REQUIRED_COLUMNS:
                val = r.get(col)
                if val is None or (isinstance(val, str) and not val.strip()):
                    issues.append(f"Record {i+1}: missing {col}")

        if issues:
            self.logger.warning(f"Input validation found {len(issues)} issues:")
            for iss in issues[:10]:
                self.logger.warning(f"  - {iss}")
        else:
            self.logger.info("Input validation: ALL RECORDS VALID (REAL data, no duplicates)")

        # Sample data check
        sample_count = sum(1 for r in self.records if r.get("data_mode") == "SAMPLE")
        if sample_count > 0:
            raise ValueError(
                f"FATAL: {sample_count} sample data records found. "
                "AI reading requires REAL data only. Aborting."
            )

        # Subset check: ai_reading must be subset of final pool
        final_path = self.project_dir / "07_candidate_pools" / "final_candidate_pool.xlsx"
        if final_path.exists():
            final_df = pd.read_excel(final_path)
            if "doi" in final_df.columns:
                final_dois = set(final_df["doi"].dropna())
                ai_df = pd.DataFrame(self.records)
                if "doi" in ai_df.columns:
                    ai_dois = set(ai_df["doi"].dropna())
                    if not ai_dois.issubset(final_dois):
                        extra = ai_dois - final_dois
                        self.logger.warning(f"AI reading records NOT in final pool: {len(extra)} DOIs")
                    else:
                        self.logger.info("Subset check: AI reading IS subset of final pool ✓")
                else:
                    self.logger.warning("AI reading pool missing 'doi' column — subset check skipped")
            else:
                self.logger.warning("Final pool missing 'doi' column — subset check skipped")

    def _generate_batch_prompts(self, batch_size: int) -> List[Tuple[int, str]]:
        """Generate batch prompts for all records."""
        batches = []
        for i in range(0, len(self.records), batch_size):
            batch_records = self.records[i:i + batch_size]
            batch_id = (i // batch_size) + 1
            prompt = self.card_builder.build_batch_prompt(batch_records, batch_id, i + 1)
            batches.append((batch_id, prompt))
            self.logger.info(
                f"  Batch {batch_id:03d}: {len(batch_records)} records (cards {i+1}-{i+len(batch_records)})"
            )
        return batches

    @staticmethod
    def _compute_reading_levels(cards: List[Dict[str, Any]]) -> Dict[str, int]:
        """Compute reading level distribution from cards (v0.4.5)."""
        levels = {"full_text": 0, "abstract_only": 0, "metadata_only": 0}
        for card in cards:
            level = card.get("ai_reading_level", "metadata_only")
            if level in levels:
                levels[level] += 1
        return levels

    def _export_prompt_batches(self, batches: List[Tuple[int, str]]):
        """Export batch prompts to markdown files."""
        prompt_dir = self.project_dir / "10_ai_reading" / "prompt_batches"
        prompt_dir.mkdir(parents=True, exist_ok=True)

        manifest_rows = []

        for batch_id, prompt in batches:
            # Save batch prompt
            path = prompt_dir / f"batch_{batch_id:03d}_prompt.md"
            path.write_text(prompt, encoding="utf-8")

            # Count records
            record_count = prompt.count("### Paper")
            manifest_rows.append({
                "batch_id": batch_id,
                "filename": path.name,
                "record_count": record_count,
                "status": "ready_for_ai",
            })

        # Save manifest
        manifest_path = prompt_dir / "batch_manifest.xlsx"
        pd.DataFrame(manifest_rows).to_excel(manifest_path, index=False)

        self.logger.info(
            f"Exported {len(batches)} batch prompts to {prompt_dir}"
        )

    def _create_ai_outputs_readme(self):
        """Create README in ai_outputs directory."""
        ai_outputs_dir = self.project_dir / "10_ai_reading" / "ai_outputs"
        ai_outputs_dir.mkdir(parents=True, exist_ok=True)

        readme = ai_outputs_dir / "README_PASTE_AI_OUTPUTS_HERE.md"
        readme.write_text("""# AI Outputs Directory

Paste your Claude / DeepSeek / ChatGPT JSON outputs here.

## Instructions

1. Copy a batch prompt from `../prompt_batches/batch_XXX_prompt.md`
2. Paste it into Claude / DeepSeek / ChatGPT
3. Copy the AI's JSON response
4. Save it here as `batch_001_output.json`, `batch_002_output.json`, etc.
5. Run the import script:

```
python scripts/import_ai_reading_outputs.py --project "projects/Your_Project"
```

## File Naming Convention

- `batch_001_output.json` — AI output for batch 1
- `batch_002_output.json` — AI output for batch 2
- ...

## JSON Format Required

Each file must contain:

```json
{
  "literature_cards": [
    {
      "literature_id": "LIT_XXX",
      "title": "...",
      "research_object": "...",
      ...
    }
  ]
}
```

## Validation

After import, the validator checks:
- literature_id matches source records
- No hallucinated DOIs or authors
- All required fields present
- Confidence levels are reasonable

See `../summary_reports/ai_output_validation_report.md` for results.
""", encoding="utf-8")

        self.logger.info(f"Created AI outputs README at {ai_outputs_dir}")

    def _save_summary_report(
        self,
        card_paths: Dict[str, List[Path]],
        matrix_paths: Dict[str, Path],
        batches: List[Tuple[int, str]],
        outline_en: Path,
        outline_cn: Path,
        evidence_map: Path,
        prompt_paths: Dict[str, Path],
        reading_levels: Dict[str, int] = None,
    ) -> Path:
        """Save v0.4 summary report."""
        report_dir = self.project_dir / "10_ai_reading" / "summary_reports"
        report_dir.mkdir(parents=True, exist_ok=True)

        md = f"""# v0.4.0 AI Reading Layer — Summary Report

**Generated**: {datetime.now().isoformat()}
**Mode**: {self.mode}
**Project**: {self.project_dir.name}
**Topic**: Generative AI in Design Education

## Reading Card Generation

- **Records processed**: {len(self.records)}
- **Card templates generated**: {len(self.cards)}
- **MD cards**: {len(card_paths.get('md', []))}
- **JSON cards**: {len(card_paths.get('json', []))}

## Reading Level Distribution (v0.4.5)

- **Full-text reading**: {reading_levels.get('full_text', 0) if reading_levels else 0}
- **Abstract-only reading**: {reading_levels.get('abstract_only', 0) if reading_levels else 0}
- **Metadata-only reading**: {reading_levels.get('metadata_only', 0) if reading_levels else 0}

## Batch Prompts

- **Total batches**: {len(batches)}
- **Batch size**: {batches[0][1].count('### Paper') if batches else 0} records per batch
- **Prompt directory**: `10_ai_reading/prompt_batches/`

### Batches

| Batch | Records |
|-------|---------|
"""
        for batch_id, prompt in batches:
            count = prompt.count("### Paper")
            md += f"| {batch_id:03d} | {count} |\n"

        md += f"""
## Synthesis Matrices

| Matrix | Rows | Path |
|--------|------|------|
"""
        for name, path in matrix_paths.items():
            try:
                df = pd.read_excel(path)
                rows = len(df)
            except Exception:
                rows = "?"
            md += f"| {name} | {rows} | {path.name} |\n"

        md += f"""
## Revised Outline

- **English**: {outline_en.name}
- **Chinese**: {outline_cn.name}
- **Evidence Map**: {evidence_map.name}

## Section Writing Prompts

| Section | Prompt File |
|---------|-------------|
"""
        for section_key, path in prompt_paths.items():
            md += f"| {section_key} | {path.name} |\n"

        md += """
## Known Limitations

1. Blank cards contain only metadata — AI must fill in analysis fields
2. Synthesis matrices are structural scaffolds — content needs AI-populated cards
3. Evidence map assigns literature by keyword overlap — manual refinement recommended
4. No API calls were made — all prompts exported for manual AI interaction
5. Quality score = B (70% abstract fill rate) — some cards will be metadata_only

## Ready for v0.5 Writing?

**Not yet.** Cards need to be populated by AI first.
After AI populates all cards:
  1. Run `scripts/import_ai_reading_outputs.py`
  2. Run validation
  3. Regenerate synthesis matrices with populated data
  4. Then proceed to v0.5 writing

## Next Steps

1. Copy batch prompts from `10_ai_reading/prompt_batches/` to Claude/DeepSeek
2. Paste AI responses into `10_ai_reading/ai_outputs/`
3. Run `python scripts/import_ai_reading_outputs.py --project "projects/XXX"`
4. Check `summary_reports/ai_output_validation_report.md`
5. Review populated reading cards
6. Review synthesis matrices
"""

        path = report_dir / "v0.4_ai_reading_report.md"
        path.write_text(md, encoding="utf-8")
        self.logger.info(f"Summary report saved: {path}")
        return path
