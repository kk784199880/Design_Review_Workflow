"""
Main entry point for Design Review Workflow.
Orchestrates the full literature review pipeline.
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from .config_loader import get_config
from .project_manager import ProjectManager
from .query_builder import QueryBuilder
from .metadata_fetcher import MetadataFetcher
from .deduplicator import Deduplicator
from .pdf_finder import PDFFinder
from .matrix_builder import MatrixBuilder
from .card_generator import CardGenerator
from .outline_generator import OutlineGenerator
from .ai_interface import AIInterface
from .verifier import Verifier
from .relevance_scorer import RelevanceScorer
from .classifier import Classifier
from .prisma_builder import PRISMABuilder
from .visualizer import Visualizer
from .data_quality_auditor import DataQualityAuditor
from .candidate_pool_builder import CandidatePoolBuilder
from .utils import setup_logging


class DesignReviewWorkflow:
    """Orchestrates the complete literature review pipeline."""

    def __init__(self):
        self.config = get_config()
        self.logger = setup_logging(self.config.log_level)
        self.project_manager = ProjectManager()
        self.query_builder = QueryBuilder()
        self.metadata_fetcher = MetadataFetcher()
        self.deduplicator = Deduplicator()
        self.pdf_finder = PDFFinder()
        self.matrix_builder = MatrixBuilder()
        self.card_generator = CardGenerator()
        self.outline_generator = OutlineGenerator()
        self.ai_interface = AIInterface(self.config)
        self.verifier = Verifier()
        self.relevance_scorer = RelevanceScorer()
        self.classifier = Classifier()
        self.prisma_builder = PRISMABuilder()
        self.visualizer = Visualizer()
        self.data_quality_auditor = DataQualityAuditor()
        self.candidate_pool_builder = CandidatePoolBuilder()
        self._search_log_entries = []

    def run(
        self,
        config: Dict[str, Any],
        use_sample_data: bool = False,
    ) -> Path:
        """Run the complete review workflow.

        Args:
            config: Project configuration dict
            use_sample_data: Use sample data instead of live API calls

        Returns:
            Path to created project directory
        """
        topic = config.get("topic", "Untitled Review")
        data_mode_str = "SAMPLE" if use_sample_data else "REAL"

        self.logger.info("=" * 60)
        self.logger.info(f"Design Review Workflow - Starting ({data_mode_str} mode)")
        self.logger.info(f"Topic: {topic}")
        self.logger.info("=" * 60)

        # Step 1: Create project
        self.logger.info(f"Step 1/13: Creating project...")
        project_dir = self.project_manager.create_project(config)

        # Step 2: Build search queries
        self.logger.info("Step 2/13: Building search queries...")
        queries = self.query_builder.build_all_queries(
            topic=topic,
            time_range=config.get("time_range", {"start": 2015, "end": 2026}),
        )
        self.query_builder.save_search_strategy(
            project_dir, queries, topic, config.get("review_type", "Scoping Review")
        )

        # Step 3: Fetch metadata
        self.logger.info("Step 3/13: Fetching metadata...")
        databases = config.get("databases", ["OpenAlex", "Crossref"])
        max_results = config.get("max_results")

        if use_sample_data:
            all_records = self._fetch_sample(project_dir)
        else:
            all_records = self._fetch_real(
                queries=queries,
                databases=databases,
                project_dir=project_dir,
                max_results=max_results,
                time_range=config.get("time_range"),
            )

        if not all_records:
            if not use_sample_data:
                self.logger.warning(
                    "Real search returned zero results. "
                    "Check network, search terms, or API limits. "
                    "Not falling back to sample data automatically."
                )
                print()
                print("=" * 60)
                print("  WARNING: No results from real search.")
                print("  Possible causes:")
                print("    1. Network connection issues")
                print("    2. API rate limits or blocks")
                print("    3. Search terms too narrow")
                print("    4. No matching publications in time range")
                print()
                print("  Suggestions:")
                print("    - Check internet connection")
                print("    - Try broader search terms")
                print("    - Expand time range")
                print("    - Run with --sample for demo")
                print("=" * 60)
            return project_dir

        self.logger.info(f"Total records: {len(all_records)}")

        # Step 4: Deduplicate and clean
        self.logger.info("Step 4/13: Deduplicating and cleaning...")
        cleaned_records = self.deduplicator.clean_records(all_records)
        unique_records, duplicates, dup_report = self.deduplicator.deduplicate(
            cleaned_records
        )

        # Save with data-mode-aware names
        prefix = "sample_" if use_sample_data else "real_"
        self.deduplicator.save_results(
            project_dir, unique_records, duplicates, prefix=prefix
        )
        self._save_duplicate_report_md(
            project_dir, len(all_records), len(unique_records), len(duplicates), prefix
        )

        # Step 4.5: Year range filter (safety net — catches API filter misses)
        out_of_range = []
        time_range = config.get("time_range", {})
        if time_range and not use_sample_data:
            unique_records, out_of_range = self._filter_by_year(
                unique_records, time_range, project_dir
            )
            self.logger.info(
                f"Year filter: {len(unique_records)} in range, "
                f"{len(out_of_range)} out of range ({time_range.get('start')}-{time_range.get('end')})"
            )

        # Step 5: Check OA status
        self.logger.info("Step 5/13: Checking open access status...")
        unique_records = self.pdf_finder.check_oa_status(
            unique_records,
            unpaywall_email=self.config.unpaywall_email,
        )
        self.pdf_finder.save_oa_report(project_dir)

        # Step 6: Verify records
        self.logger.info("Step 6/13: Verifying records...")
        unique_records = self.verifier.verify_all(unique_records)
        self.verifier.generate_report(project_dir)

        # Step 7: Relevance scoring
        self.logger.info("Step 7/13: Scoring relevance...")
        unique_records = self.relevance_scorer.score_all(unique_records)
        self.relevance_scorer.generate_report(project_dir)
        self.relevance_scorer.save_results(unique_records, project_dir, prefix=prefix)

        # Step 8: Classification
        self.logger.info("Step 8/13: Classifying themes/methods/theories...")
        unique_records = self.classifier.classify_all(unique_records)
        self.classifier.generate_report(project_dir)
        self.classifier.build_classification_matrix(unique_records, project_dir, prefix=prefix)

        # Step 9: PRISMA flow diagram
        self.logger.info("Step 9/13: Building PRISMA flow...")
        dedup_stats = {
            "total_input": len(all_records),
            "total_duplicates": len(duplicates),
            "unique_output": len(unique_records),
        }
        self.prisma_builder.build_prisma(
            unique_records,
            project_dir,
            dedup_stats=dedup_stats,
            search_log=self._search_log_entries,
            prefix=prefix,
        )

        # Step 10: Visualizations
        self.logger.info("Step 10/13: Generating charts and statistics...")
        self.visualizer.generate_all(unique_records, project_dir)

        # Step 11: Build matrices and outputs
        self.logger.info("Step 11/13: Building outputs...")
        is_sample = use_sample_data

        # Literature matrix
        self.matrix_builder.build_matrix(
            unique_records,
            project_dir,
            include_sample=is_sample,
            prefix=prefix,
        )
        self.matrix_builder.build_theme_template(project_dir)
        self.matrix_builder.build_method_template(project_dir)

        # Search log
        self._save_search_log(project_dir, queries, prefix, is_sample)

        # Reading cards
        max_cards = 20 if is_sample else None
        self.card_generator.generate_template(project_dir)
        self.card_generator.generate_all_cards(
            unique_records, project_dir, max_cards=max_cards
        )

        # Outlines
        self.outline_generator.generate_all(config, project_dir)

        # Export references
        self._export_references(unique_records, project_dir)

        # AI prompts
        self._generate_ai_prompts(project_dir, config)

        # Step 12: Data Quality Audit (v0.3.3)
        self.logger.info("Step 12/13: Running data quality audit...")
        year_filter_config = None
        if time_range:
            year_filter_config = {
                "requested_start": time_range.get("start"),
                "requested_end": time_range.get("end"),
                "out_of_range_count": len(out_of_range),
                "out_of_range_file": "03_metadata_cleaned/out_of_range_records.xlsx",
            }
        audit_report = self.data_quality_auditor.audit(unique_records, year_filter_config)
        audit_dir = project_dir / "06_analysis"
        self.data_quality_auditor.save_report(audit_report, audit_dir)
        self.data_quality_auditor.save_xlsx(audit_report, audit_dir)

        # Step 13: Build candidate pools (v0.3.1)
        self.logger.info("Step 13/13: Building candidate pools...")
        pools_dir = project_dir / "07_candidate_pools"
        self.candidate_pool_builder.build_pools(unique_records, dedup_stats=dedup_stats)
        self.candidate_pool_builder.save_pools(pools_dir, project_config=config)

        # Print summary
        oa_stats = self.pdf_finder.stats
        rel_stats = self.relevance_scorer.stats
        cls_stats = self.classifier.stats
        prisma_stats = self.prisma_builder.stats
        dedup_levels = self.deduplicator.stats
        pool_stats = self.candidate_pool_builder.stats
        audit = self.data_quality_auditor.stats
        print()
        print("=" * 60)
        print(f"  WORKFLOW COMPLETE ({data_mode_str} mode) - v0.3.2")
        print("=" * 60)
        print(f"  Project: {project_dir.name}")
        print(f"  Records: {len(unique_records)} unique")
        print(f"  Duplicates removed: {len(duplicates)}")
        if dedup_levels:
            print(f"  Dedup: L1(DOI)={dedup_levels.get('level_1_doi_duplicates', 0)} "
                  f"L2(Title)={dedup_levels.get('level_2_title_duplicates', 0)} "
                  f"L3(Title>=.94+Yr)={dedup_levels.get('level_3_title_similarity_year_duplicates', 0)} "
                  f"L4(Title>=.90+Auth+Yr±1)={dedup_levels.get('level_4_title_author_year_duplicates', 0)} "
                  f"L5(NoDOI+Title>=.88+Jrnl+Yr)={dedup_levels.get('level_5_doi_missing_title_journal_year_duplicates', 0)}")
            if dedup_levels.get('potential_duplicates_flagged', 0) > 0:
                print(f"  Potential duplicates flagged: {dedup_levels.get('potential_duplicates_flagged', 0)}")
        print(f"  OA PDFs found: {oa_stats.get('open_access', 0)}")
        print(f"  Verified: {self.verifier.stats.get('verified_basic', 0)}")
        print(f"  --- Quality Layer ---")
        print(f"  Relevance: {rel_stats.get('high', 0)} high / {rel_stats.get('medium', 0)} medium / {rel_stats.get('low', 0)} low / {rel_stats.get('exclude_candidate', 0)} exclude")
        print(f"  Themes classified: {cls_stats.get('theme_classified', 0)}")
        print(f"  Methods classified: {cls_stats.get('method_classified', 0)}")
        print(f"  PRISMA final candidates: {prisma_stats.get('final_candidates', 0)}")
        print(f"  --- Candidate Pools (v0.3.2) ---")
        print(f"  Final: {pool_stats.get('final_pool', 0)} | "
              f"AI Reading: {pool_stats.get('ai_reading_total', 0)}/{pool_stats.get('ai_reading_max', 50)} "
              f"(Core={pool_stats.get('ai_priority_1_core', 0)} "
              f"Supporting={pool_stats.get('ai_priority_2_supporting', 0)} "
              f"ManCheck={pool_stats.get('ai_priority_3_manual_check', 0)}) | "
              f"Manual: {pool_stats.get('manual_review', 0)} | "
              f"Excluded: {pool_stats.get('excluded', 0)}")
        print(f"  Data quality score: {audit.get('overall_quality_score', '?')}")
        print("=" * 60)

        return project_dir

    @staticmethod
    def _filter_by_year(
        records: List[Dict[str, Any]],
        time_range: Dict[str, int],
        project_dir: Path,
    ) -> tuple:
        """Filter records by publication year (post-dedup safety net).

        Removes records whose year is outside the requested range and saves
        them to out_of_range_records.xlsx.

        Args:
            records: List of standardized metadata dicts
            time_range: Dict with 'start' and 'end' years
            project_dir: Project directory for saving filtered records

        Returns:
            (in_range_records, out_of_range_records) tuple
        """
        try:
            import pandas as pd
        except ImportError:
            pd = None

        start = time_range.get("start")
        end = time_range.get("end")

        if start is None and end is None:
            return records, []

        in_range = []
        out_of_range = []

        for r in records:
            year = r.get("year")
            try:
                y = int(year) if year is not None else None
            except (ValueError, TypeError):
                y = None

            if y is None:
                # Keep records with no year (can't judge)
                in_range.append(r)
            elif start and y < start:
                r["_year_filter_skip"] = f"year={y} < start={start}"
                out_of_range.append(r)
            elif end and y > end:
                r["_year_filter_skip"] = f"year={y} > end={end}"
                out_of_range.append(r)
            else:
                in_range.append(r)

        # Save out-of-range records
        if out_of_range and pd is not None:
            clean_dir = Path(project_dir) / "03_metadata_cleaned"
            clean_dir.mkdir(parents=True, exist_ok=True)
            out_path = clean_dir / "out_of_range_records.xlsx"
            pd.DataFrame(out_of_range).to_excel(out_path, index=False)
            logger = logging.getLogger("DesignReview")
            logger.info(f"Saved {len(out_of_range)} out-of-range records to {out_path}")

        return in_range, out_of_range

    def _fetch_sample(self, project_dir: Path) -> List[Dict[str, Any]]:
        """Fetch sample data for demo."""
        self.logger.warning("*** USING SAMPLE DATA - NOT REAL LITERATURE ***")

        records = self.metadata_fetcher.generate_sample_data()

        # Add data mode
        for r in records:
            r["data_mode"] = "SAMPLE"
            r["retrieval_status"] = "SAMPLE"
            r["source_url"] = ""
            r["verification_status"] = "sample_only"

        # Save sample data
        from .utils import save_json

        save_json(
            records,
            project_dir / "02_metadata_raw" / "sample_data.json",
            self.logger,
        )

        # Record in search log
        self._search_log_entries.append({
            "Date": datetime.now().isoformat(),
            "Database": "SAMPLE_DATA",
            "Query": "N/A (sample data)",
            "Request_Time": datetime.now().isoformat(),
            "Status": "SAMPLE",
            "Returned_Count": len(records),
            "Error_Message": "",
            "Data_Mode": "SAMPLE",
        })
        return records

    def _fetch_real(
        self,
        queries: Dict[str, str],
        databases: List[str],
        project_dir: Path,
        max_results: int = None,
        time_range: Dict[str, int] = None,
    ) -> List[Dict[str, Any]]:
        """Fetch real data from live APIs."""
        if max_results is None:
            max_results = self.config.max_results_per_source
        if time_range is None:
            time_range = {"start": 2015, "end": 2026}

        all_records = []

        # OpenAlex
        if "OpenAlex" in databases:
            try:
                query = queries.get("OpenAlex", "")
                records = self.metadata_fetcher.fetch_openalex(
                    query=query,
                    max_results=max_results,
                    project_dir=project_dir,
                    start_year=time_range.get("start"),
                    end_year=time_range.get("end"),
                )
                for r in records:
                    r["data_mode"] = "REAL"
                    r["retrieval_status"] = "OK"
                all_records.extend(records)

                self._search_log_entries.append({
                    "Date": datetime.now().isoformat(),
                    "Database": "OpenAlex",
                    "Query": query[:200],
                    "Request_Time": datetime.now().isoformat(),
                    "Status": "OK" if records else "EMPTY",
                    "Returned_Count": len(records),
                    "Error_Message": "" if records else "No results returned",
                    "Data_Mode": "REAL",
                })
                self.logger.info(f"OpenAlex: {len(records)} records")
            except Exception as e:
                self.logger.error(f"OpenAlex failed: {e}")
                self._search_log_entries.append({
                    "Date": datetime.now().isoformat(),
                    "Database": "OpenAlex",
                    "Query": queries.get("OpenAlex", "")[:200],
                    "Request_Time": datetime.now().isoformat(),
                    "Status": "FAILED",
                    "Returned_Count": 0,
                    "Error_Message": str(e),
                    "Data_Mode": "FAILED",
                })

        # Crossref
        if "Crossref" in databases:
            try:
                query = queries.get("Crossref", "")
                records = self.metadata_fetcher.fetch_crossref(
                    query=query,
                    max_results=max_results,
                    project_dir=project_dir,
                    start_year=time_range.get("start"),
                    end_year=time_range.get("end"),
                )
                for r in records:
                    r["data_mode"] = "REAL"
                    r["retrieval_status"] = "OK"
                all_records.extend(records)

                self._search_log_entries.append({
                    "Date": datetime.now().isoformat(),
                    "Database": "Crossref",
                    "Query": query[:200],
                    "Request_Time": datetime.now().isoformat(),
                    "Status": "OK" if records else "EMPTY",
                    "Returned_Count": len(records),
                    "Error_Message": "" if records else "No results returned",
                    "Data_Mode": "REAL",
                })
                self.logger.info(f"Crossref: {len(records)} records")
            except Exception as e:
                self.logger.error(f"Crossref failed: {e}")
                self._search_log_entries.append({
                    "Date": datetime.now().isoformat(),
                    "Database": "Crossref",
                    "Query": queries.get("Crossref", "")[:200],
                    "Request_Time": datetime.now().isoformat(),
                    "Status": "FAILED",
                    "Returned_Count": 0,
                    "Error_Message": str(e),
                    "Data_Mode": "FAILED",
                })

        # Semantic Scholar
        if "Semantic Scholar" in databases or "Semantic_Scholar" in databases:
            try:
                query = queries.get("Semantic_Scholar", queries.get("Semantic Scholar", ""))
                records = self.metadata_fetcher.fetch_semantic_scholar(
                    query=query,
                    max_results=max_results,
                    project_dir=project_dir,
                    start_year=time_range.get("start"),
                    end_year=time_range.get("end"),
                )
                for r in records:
                    r["data_mode"] = "REAL"
                    r["retrieval_status"] = "OK"
                all_records.extend(records)

                self._search_log_entries.append({
                    "Date": datetime.now().isoformat(),
                    "Database": "Semantic Scholar",
                    "Query": query[:200],
                    "Request_Time": datetime.now().isoformat(),
                    "Status": "OK" if records else "EMPTY",
                    "Returned_Count": len(records),
                    "Error_Message": "" if records else "No results returned",
                    "Data_Mode": "REAL",
                })
                self.logger.info(f"Semantic Scholar: {len(records)} records")
            except Exception as e:
                self.logger.error(f"Semantic Scholar failed: {e}")
                self._search_log_entries.append({
                    "Date": datetime.now().isoformat(),
                    "Database": "Semantic Scholar",
                    "Query": queries.get("Semantic_Scholar", queries.get("Semantic Scholar", ""))[:200],
                    "Request_Time": datetime.now().isoformat(),
                    "Status": "FAILED",
                    "Returned_Count": 0,
                    "Error_Message": str(e),
                    "Data_Mode": "FAILED",
                })

        return all_records

    def _save_search_log(
        self,
        project_dir: Path,
        queries: Dict[str, str],
        prefix: str,
        is_sample: bool,
    ):
        """Save search log as Excel."""
        try:
            import pandas as pd
        except ImportError:
            self.logger.warning("pandas required for search log")
            return

        log_dir = project_dir / "01_search_logs"
        log_dir.mkdir(parents=True, exist_ok=True)

        columns = [
            "Date", "Database", "Query", "Request_Time",
            "Status", "Returned_Count", "Error_Message", "Data_Mode",
        ]

        if self._search_log_entries:
            df = pd.DataFrame(self._search_log_entries, columns=columns)
        else:
            df = pd.DataFrame(columns=columns)

        filepath = log_dir / f"{prefix}search_log.xlsx"
        self.matrix_builder._save_formatted_excel(df, filepath)
        self.logger.info(f"Search log saved: {filepath}")

    def _save_duplicate_report_md(
        self,
        project_dir: Path,
        total_input: int,
        unique_count: int,
        dup_count: int,
        prefix: str,
    ):
        """Save duplicate report as markdown."""
        clean_dir = project_dir / "03_metadata_cleaned"
        clean_dir.mkdir(parents=True, exist_ok=True)

        report = f"""# Duplicate Report (v0.3.2)

- **Date**: {datetime.now().isoformat()}
- **Total input**: {total_input}
- **Unique records**: {unique_count}
- **Duplicates removed**: {dup_count}
- **Deduplication rate**: {dup_count / max(total_input, 1) * 100:.1f}%

## Methods Applied (Conservative 5-Level)
1. DOI exact match (case-insensitive, normalized)
2. Normalized title exact match (lowercase, no punctuation, collapsed whitespace)
3. Title similarity >= 0.94 + same year
4. Title similarity >= 0.90 + same first author + year ±1
5. DOI missing + title similarity >= 0.88 + same journal + year

## Note
- All confirmed duplicate records have been saved to `duplicate_pairs.xlsx`
- Duplicate groups (with primary records) saved to `duplicate_groups.xlsx`
- Potential duplicates (below confirmed threshold) saved to `potential_duplicate_pairs.xlsx`
- Potential duplicates are NOT auto-merged — they go to manual review
- Cross-source overlap analysis saved to `cross_source_overlap.xlsx`
"""
        filepath = clean_dir / f"{prefix}duplicate_report.md"
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(report)
        self.logger.info(f"Duplicate report saved: {filepath}")

    def _export_references(
        self, records: List[Dict[str, Any]], project_dir: Path
    ):
        """Export references in BibTeX and RIS formats."""
        export_dir = project_dir / "08_exports"

        bib_lines = []
        ris_lines = []

        for i, record in enumerate(records):
            doi = record.get("doi", "")
            title = record.get("title", "Unknown")
            authors = record.get("authors", "Unknown")
            year = record.get("year", "")
            journal = record.get("journal", "")
            abstract = (record.get("abstract") or "")[:500]

            first_author = (
                authors.split(";")[0].split(",")[0].strip()
                if authors else "Unknown"
            )
            first_word = title.split()[0] if title else "unknown"
            key = f"{first_author}{year}{first_word}".replace(" ", "")

            data_mode = record.get("data_mode", "UNKNOWN")
            sample_note = " *** SAMPLE DATA - NOT REAL ***" if data_mode == "SAMPLE" else ""

            bib = f"""@article{{{key},
  title = {{{title}}},
  author = {{{authors}}},
  year = {{{year}}},
  journal = {{{journal}}},
  doi = {{{doi}}},
  abstract = {{{abstract}}},
  note = {{{data_mode}{sample_note}}}
}}"""
            bib_lines.append(bib)

            ris = f"""TY  - JOUR
TI  - {title}
AU  - {authors}
PY  - {year}
JO  - {journal}
DO  - {doi}
AB  - {abstract}
N1  - Data mode: {data_mode}
ER  -"""
            ris_lines.append(ris)

        bib_path = export_dir / "references.bib"
        with open(bib_path, "w", encoding="utf-8") as f:
            f.write("\n\n".join(bib_lines))
        self.logger.info(f"BibTeX exported: {bib_path}")

        ris_path = export_dir / "references.ris"
        with open(ris_path, "w", encoding="utf-8") as f:
            f.write("\n\n".join(ris_lines))
        self.logger.info(f"RIS exported: {ris_path}")

        # Placeholder docx
        try:
            from docx import Document

            doc = Document()
            doc.add_heading("Literature Review Report", 0)
            doc.add_paragraph(
                "This is a placeholder template. "
                f"Data mode: {records[0].get('data_mode', 'UNKNOWN') if records else 'N/A'}"
            )
            doc.add_paragraph("Generated by Design Review Workflow v0.3.2")
            doc.save(str(export_dir / "final_report_template.docx"))
        except ImportError:
            txt_path = export_dir / "final_report_template.txt"
            with open(txt_path, "w", encoding="utf-8") as f:
                f.write("[Placeholder: Review report will be written here]\n")
            self.logger.info(f"Placeholder saved: {txt_path}")
        except Exception as e:
            self.logger.warning(f"Could not create DOCX: {e}")

    def _generate_ai_prompts(
        self, project_dir: Path, config: Dict[str, Any]
    ):
        """Generate AI prompt package for the project."""
        prompts_dir = project_dir / "09_ai_prompts"
        prompts_dir.mkdir(parents=True, exist_ok=True)

        topic = config.get("topic", "Your Topic")
        review_type = config.get("review_type", "Scoping Review")

        prompts = {
            "01_screening_prompt.md": self._build_screening_prompt(topic, review_type),
            "02_paper_summary_prompt.md": self._build_summary_prompt(topic),
            "03_theme_classification_prompt.md": self._build_theme_prompt(topic),
            "04_method_extraction_prompt.md": self._build_method_prompt(topic),
            "05_review_outline_refinement_prompt.md": self._build_outline_prompt(topic, review_type),
            "06_section_drafting_prompt.md": self._build_drafting_prompt(topic, review_type),
        }

        for filename, content in prompts.items():
            filepath = prompts_dir / filename
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)

        self.logger.info(f"AI prompts saved to {prompts_dir}")

    # Prompt builders
    def _build_screening_prompt(self, topic: str, review_type: str) -> str:
        return f"""# Paper Screening Prompt

## Task
Screen literature records from `06_analysis/literature_matrix.xlsx` for a **{review_type}** on **{topic}**.

## Instructions
1. Read each record's title, abstract, and keywords from the literature matrix
2. Apply the inclusion/exclusion criteria from `00_project_config/inclusion_exclusion_criteria.md`
3. For each paper, decide: INCLUDE / EXCLUDE / UNCERTAIN
4. Record decisions in the "Inclusion_Decision" and "Exclusion_Reason" columns

## Constraints
- Only use data from `literature_matrix.xlsx` and `reading cards`
- Do NOT fabricate or invent any literature
- Do NOT generate fake DOIs
- If `data_mode = SAMPLE`, skip the record (mark as "SAMPLE - skip")
- If uncertain, mark as "needs_manual_check"

## Output Format
Paper ID | Decision | Reason
1 | INCLUDE | Relevant to design education
2 | EXCLUDE | Not about AI
3 | UNCERTAIN | Unclear from abstract

## Data Source
- `06_analysis/literature_matrix.xlsx`
- `05_reading_cards/`
"""

    def _build_summary_prompt(self, topic: str) -> str:
        return f"""# Paper Summary Prompt

## Task
Summarize each included paper from the literature matrix on **{topic}**.

## Instructions
For each paper with `Inclusion_Decision = INCLUDE`:
1. Read the paper's abstract, keywords, and metadata
2. Write a structured summary:
   - **Research aim** (1 sentence)
   - **Method** (1-2 sentences)
   - **Key findings** (2-3 bullets)
   - **Design relevance** (1 sentence)
3. Record findings in the matrix

## Constraints
- Only use data from `literature_matrix.xlsx` and reading cards
- Do NOT fabricate findings
- If information is insufficient, write "Insufficient data - needs full text"
- Do NOT invent DOIs or citations
- Mark uncertain conclusions with "(uncertain - based on abstract only)"

## Data Source
- `06_analysis/literature_matrix.xlsx`
- `05_reading_cards/`
"""

    def _build_theme_prompt(self, topic: str) -> str:
        return f"""# Theme Classification Prompt

## Task
Classify each included paper into thematic categories for the review on **{topic}**.

## Instructions
1. Review all papers marked INCLUDE in the literature matrix
2. Identify 4-6 major themes that span multiple papers
3. For each paper, assign:
   - Primary theme
   - Secondary theme (if applicable)
   - Confidence level (HIGH / MEDIUM / LOW)

## Design-specific themes to consider
- AI tool integration in design education
- Student learning outcomes and assessment
- Ethical considerations and academic integrity
- Design process transformation
- Creativity and ideation
- Instructor perspectives and pedagogy
- Human-AI collaboration in design
- Design curriculum development

## Constraints
- Base classification on actual paper content (title, abstract, keywords)
- Do NOT fabricate themes from non-existent papers
- If a paper doesn't fit any theme, create a new theme with clear rationale
- Mark SAMPLE data papers as "SAMPLE - skip"

## Data Source
- `06_analysis/literature_matrix.xlsx`
- `05_reading_cards/`
"""

    def _build_method_prompt(self, topic: str) -> str:
        return f"""# Methodology Extraction Prompt

## Task
Extract and classify the research methods used in papers on **{topic}**.

## Instructions
For each included paper:
1. Identify the research design (experimental, case study, survey, etc.)
2. Extract sample/participant information
3. Identify data collection methods
4. Identify analysis approach
5. Rate methodological strength (1-5) based on available information
6. Note any methodological limitations

## Method categories
- Experimental / Quasi-experimental
- Survey / Questionnaire
- Qualitative (Interview, Focus Group)
- Case Study
- Mixed Methods
- Design-Based Research
- Action Research
- Content Analysis
- Systematic / Scoping Review
- Theoretical / Conceptual
- Computational / AI-based

## Constraints
- Only extract what is stated in the abstract/metadata
- If method is unclear, mark as "unclear - needs full text"
- Do NOT invent methodological details
- Use Paper ID to reference specific records

## Data Source
- `06_analysis/literature_matrix.xlsx`
"""

    def _build_outline_prompt(self, topic: str, review_type: str) -> str:
        return f"""# Review Outline Refinement Prompt

## Task
Refine the auto-generated outline for a **{review_type}** on **{topic}**.

## Current Outline
See `07_writing/review_outline_en.md` for the auto-generated outline.

## Instructions
1. Review the current outline structure
2. Based on the actual literature in `literature_matrix.xlsx`:
   - Adjust section headings to match identified themes
   - Add sub-sections for important sub-themes
   - Note which papers support each section
3. Identify sections with insufficient literature coverage
4. Flag sections that may need additional searches

## Constraints
- All suggestions must be based on actual papers in the matrix
- Do NOT suggest papers not in the database
- If a section has no supporting literature, flag it as "GAP - needs additional search"
- Use Paper IDs to map papers to sections

## Data Sources
- `06_analysis/literature_matrix.xlsx`
- `07_writing/review_outline_en.md`
"""

    def _build_drafting_prompt(self, topic: str, review_type: str) -> str:
        return f"""# Section Drafting Prompt

## Task
Draft a section of the **{review_type}** on **{topic}** based on the literature matrix.

## Instructions
1. Select a section from the review outline
2. Identify all papers in the matrix tagged to this section
3. Synthesize findings across papers (NOT serial summaries)
4. Draft academic prose with proper in-text citations (Author, Year)
5. Note any contradictions or debates in the literature

## Writing guidelines
- Academic tone suitable for SSCI/AHCI journals
- Synthesis over serial summary
- Cite specific Paper IDs from the matrix
- Acknowledge limitations of available evidence
- Use hedging where appropriate ("suggests", "indicates", "may")

## Constraints
- Only cite papers that exist in the literature matrix
- Do NOT fabricate findings, DOIs, or citations
- If evidence is thin, state "limited evidence suggests..."
- Only use SAMPLE data papers if explicitly noted as illustrative
- Mark all uncertain claims with "[needs verification]"

## Data Sources
- `06_analysis/literature_matrix.xlsx` (real papers only)
- `05_reading_cards/` (for detailed notes)
- `07_writing/review_outline_en.md`
"""
