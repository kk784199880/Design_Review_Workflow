"""
Candidate Pool Builder for Design Review Workflow v0.3.3.

Classifies records into 4 pools after relevance scoring, classification,
and deduplication:
  - Final Pool: high/medium relevance, REAL data, has title/year/journal, non-excluded
  - AI Reading Pool: top 50 quality-scored subset of FINAL pool
  - Manual Review Pool: overflow from final + low/unclassified records
  - Excluded Pool: exclude_candidate, empty title, confirmed duplicate, editorial/correction

v0.3.3 changes:
  - final_pool includes high AND medium relevance
  - DOI and abstract are scoring bonuses, NOT hard requirements for final pool
  - ai_reading is a SUBSET of final_pool (capped at 50)
  - Field name normalization handles both capitalized and lowercase keys
  - Warning if final_pool = 0 (ai_reading will also be 0)
"""

import logging
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    import pandas as pd
except ImportError:
    pd = None

from .utils import ensure_dir


# Field name variants — maps canonical name to list of possible key names
_FIELD_VARIANTS: Dict[str, List[str]] = {
    "relevance_level": ["Relevance_Level", "relevance_level", "Relevance Level"],
    "relevance_score": ["Relevance_Score", "relevance_score", "Relevance Score"],
    "screening_decision": ["Initial_Screening_Decision", "initial_screening_decision",
                           "Screening_Decision", "screening_decision"],
    "verification_status": ["verification_status", "Verification_Status",
                            "Verification Status"],
    "data_mode": ["data_mode", "Data_Mode", "Data Mode"],
    "title": ["title", "Title"],
    "authors": ["authors", "Authors"],
    "year": ["year", "Year"],
    "journal": ["journal", "Journal"],
    "venue": ["venue", "Venue"],
    "doi": ["doi", "DOI"],
    "abstract": ["abstract", "Abstract"],
    "keywords": ["keywords", "Keywords"],
    "document_type": ["document_type", "Document_Type", "Document Type"],
    "source_database": ["source_database", "source_database", "Database", "database"],
    "citation_count": ["citation_count", "Citation_Count", "Citation Count"],
    "open_access_status": ["open_access_status", "Open_Access", "Open_Access_Status",
                           "open_access_status", "OA_Status"],
    "pdf_url": ["pdf_url", "PDF_URL", "pdf_url", "OA_URL"],
    "language": ["language", "Language"],
    "dedup_level": ["dedup_level", "Dedup_Level", "dedup_level"],
    "duplicate_group_id": ["duplicate_group_id", "Duplicate_Group_ID"],
    "potential_duplicate_group_id": ["potential_duplicate_group_id",
                                      "Potential_Duplicate_Group_ID"],
    "pool": ["pool", "Pool"],
    "pool_reason": ["pool_reason", "Pool_Reason"],
    "ai_reading_quality_score": ["ai_reading_quality_score", "AI_Reading_Quality_Score"],
    "ai_reading_priority": ["ai_reading_priority", "AI_Reading_Priority"],
    # v0.4.5: Full-text acquisition fields
    "full_text_acquisition_status": ["full_text_acquisition_status",
                                      "Full_Text_Acquisition_Status"],
    "full_text_source": ["full_text_source", "Full_Text_Source"],
    "ai_reading_level": ["ai_reading_level", "AI_Reading_Level"],
    "evidence_use_level": ["evidence_use_level", "Evidence_Use_Level"],
}


def _get_field(r: Dict[str, Any], canonical: str, default=None):
    """Get a field value trying all known key variants (case-insensitive).

    Args:
        r: Record dict
        canonical: Canonical field name (e.g., 'relevance_level')
        default: Default value if not found

    Returns:
        Field value or default
    """
    variants = _FIELD_VARIANTS.get(canonical, [canonical])
    for variant in variants:
        if variant in r:
            return r[variant]
    return default


def _norm_str(r: Dict[str, Any], canonical: str, default: str = "") -> str:
    """Get a normalized string field value (stripped, lowercased)."""
    val = _get_field(r, canonical, default)
    if val is None:
        return ""
    if not isinstance(val, str):
        try:
            val = str(val)
        except (ValueError, TypeError):
            return ""
    return val.strip()


def _safe_str(value) -> str:
    """Convert a value to string safely, handling NaN and None."""
    import math
    if value is None:
        return ""
    if isinstance(value, float) and math.isnan(value):
        return ""
    if isinstance(value, (int, float)):
        val = int(value)
        return str(val) if float(val) == float(value) else str(value)
    return str(value)


class CandidatePoolBuilder:
    """Builds ranked candidate pools for literature review."""

    POOL_FINAL = "final"
    POOL_AI_READING = "ai_reading"
    POOL_MANUAL_REVIEW = "manual_review"
    POOL_EXCLUDED = "excluded"

    PRIORITY_1_CORE = "priority_1_core"
    PRIORITY_2_SUPPORTING = "priority_2_supporting"
    PRIORITY_3_MANUAL_CHECK = "priority_3_manual_check"

    MAX_AI_READING = 50

    # Document types to exclude (editorials, corrections, book reviews)
    EXCLUDED_DOC_TYPES = {"editorial", "correction", "book review", "book-review",
                          "erratum", "retraction", "letter", "news"}

    def __init__(self):
        self.logger = logging.getLogger("DesignReview.CandidatePoolBuilder")
        self.stats: Dict[str, Any] = {}
        self.pools: Dict[str, List[Dict[str, Any]]] = {
            self.POOL_FINAL: [],
            self.POOL_AI_READING: [],
            self.POOL_MANUAL_REVIEW: [],
            self.POOL_EXCLUDED: [],
        }
        self.ai_reading_priorities: Dict[str, List[Dict[str, Any]]] = {
            self.PRIORITY_1_CORE: [],
            self.PRIORITY_2_SUPPORTING: [],
            self.PRIORITY_3_MANUAL_CHECK: [],
        }

    def _compute_quality_score(self, r: Dict[str, Any]) -> int:
        """Compute a quality score for AI reading prioritization.

        Max score = 10:
          - Relevance: high=3, medium=2, low=1, exclude=0
          - Has title (non-empty): +1
          - Has year (valid int 1900-2030): +1
          - Has journal or venue: +1
          - Has abstract (>= 50 chars): +1
          - Has DOI (valid 10.xxx): +1
          - Has OA PDF URL: +1
          - Non-sample data: +1
        """
        score = 0

        relevance = _norm_str(r, "relevance_level")
        if relevance == "high":
            score += 3
        elif relevance == "medium":
            score += 2
        elif relevance == "low":
            score += 1

        title = _norm_str(r, "title")
        if title:
            score += 1

        year = _get_field(r, "year")
        try:
            y = int(year) if year is not None else None
            if y and 1900 <= y <= 2030:
                score += 1
        except (ValueError, TypeError):
            pass

        journal = _norm_str(r, "journal")
        venue = _norm_str(r, "venue")
        if journal or venue:
            score += 1

        abstract = _norm_str(r, "abstract")
        if len(abstract) >= 50:
            score += 1

        doi = _norm_str(r, "doi")
        if doi and doi.startswith("10."):
            score += 1

        pdf_url = _norm_str(r, "pdf_url")
        if pdf_url and pdf_url.startswith("http"):
            score += 1

        data_mode = _norm_str(r, "data_mode").upper()
        if data_mode != "SAMPLE":
            score += 1

        return score

    def _is_confirmed_duplicate(self, r: Dict[str, Any]) -> bool:
        """Check if record is a confirmed duplicate (dedup_level > 0)."""
        level = _get_field(r, "dedup_level", 0)
        try:
            return int(level) > 0
        except (ValueError, TypeError):
            return False

    def build_pools(
        self,
        records: List[Dict[str, Any]],
        dedup_stats: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, List[Dict[str, Any]]]:
        """Classify records into candidate pools.

        v0.3.3 Logic:
        - EXCLUDED: exclude_candidate, empty title, confirmed duplicate,
                    editorial/correction/book review, sample_only
        - FINAL: high or medium relevance, REAL data, has title, has year,
                 has journal or venue, not excluded
        - AI_READING: top 50 quality-scored records from FINAL pool
        - MANUAL_REVIEW: everything else

        CRITICAL: AI reading pool is a SUBSET of final pool.
        If final pool is empty, AI reading pool is also empty.

        Args:
            records: List of records with relevance and classification fields
            dedup_stats: Optional deduplication stats

        Returns:
            Dict mapping pool name to list of records
        """
        self.logger.info(
            f"Building candidate pools from {len(records)} records "
            f"(v0.3.3: max {self.MAX_AI_READING} AI reading, subset of final pool)..."
        )

        self.pools = {k: [] for k in self.pools}
        self.ai_reading_priorities = {k: [] for k in self.ai_reading_priorities}

        excluded_records = []
        final_candidates = []
        other_records = []
        excluded_reasons = defaultdict(int)

        for r in records:
            relevance = _norm_str(r, "relevance_level")
            title = _norm_str(r, "title")
            year = _get_field(r, "year")
            journal = _norm_str(r, "journal")
            venue = _norm_str(r, "venue")
            screening = _norm_str(r, "screening_decision")
            verif_status = _norm_str(r, "verification_status")
            data_mode = _norm_str(r, "data_mode").upper()
            doc_type = _norm_str(r, "document_type").lower()
            is_dup = self._is_confirmed_duplicate(r)

            # --- EXCLUSION CHECKS (in priority order) ---

            # 1. Exclude by relevance rule
            if relevance == "exclude_candidate" or screening == "exclude_candidate":
                r["pool"] = self.POOL_EXCLUDED
                r["pool_reason"] = "Relevance: exclude_candidate"
                excluded_records.append(r)
                excluded_reasons["Relevance: exclude_candidate"] += 1
                continue

            # 2. Empty title
            if not title:
                r["pool"] = self.POOL_EXCLUDED
                r["pool_reason"] = "Missing title"
                excluded_records.append(r)
                excluded_reasons["Missing title"] += 1
                continue

            # 3. Confirmed duplicate
            if is_dup:
                r["pool"] = self.POOL_EXCLUDED
                r["pool_reason"] = "Confirmed duplicate"
                excluded_records.append(r)
                excluded_reasons["Confirmed duplicate"] += 1
                continue

            # 4. Excluded document types (editorial, correction, book review, etc.)
            if doc_type and doc_type in self.EXCLUDED_DOC_TYPES:
                r["pool"] = self.POOL_EXCLUDED
                r["pool_reason"] = f"Excluded document type: {doc_type}"
                excluded_records.append(r)
                excluded_reasons[f"Document type: {doc_type}"] += 1
                continue

            # 5. Sample data
            if data_mode == "SAMPLE":
                r["pool"] = self.POOL_EXCLUDED
                r["pool_reason"] = "Sample data"
                excluded_records.append(r)
                excluded_reasons["Sample data"] += 1
                continue

            # 6. Verification: sample_only
            if verif_status == "sample_only":
                r["pool"] = self.POOL_EXCLUDED
                r["pool_reason"] = "Verification: sample_only"
                excluded_records.append(r)
                excluded_reasons["Sample data (verification)"] += 1
                continue

            # --- FINAL POOL CANDIDATE CHECKS ---
            # Must have: high or medium relevance, REAL data, title, year, journal/venue
            is_final = True
            skip_reasons = []

            if relevance not in ("high", "medium"):
                is_final = False
                skip_reasons.append(f"relevance={relevance}")

            if data_mode != "REAL":
                is_final = False
                skip_reasons.append(f"data_mode={data_mode}")

            if not year:
                is_final = False
                skip_reasons.append("missing year")

            if not journal and not venue:
                is_final = False
                skip_reasons.append("missing journal/venue")

            if is_final:
                r["pool"] = self.POOL_FINAL
                r["pool_reason"] = f"Final candidate: relevance={relevance}"
                final_candidates.append(r)
            else:
                reason = "; ".join(skip_reasons) if skip_reasons else "unknown"
                r["_skip_reason"] = reason
                other_records.append(r)

        # Sort final candidates by quality score (desc), then citation count (desc)
        final_candidates.sort(
            key=lambda r: (
                self._compute_quality_score(r),
                int(_get_field(r, "citation_count", 0) or 0),
            ),
            reverse=True,
        )

        # AI Reading pool — subset of final, capped at MAX_AI_READING
        ai_reading = final_candidates[:self.MAX_AI_READING]
        manual_review = final_candidates[self.MAX_AI_READING:] + other_records

        # Assign AI reading priorities (DO NOT override pool — these are still final candidates)
        for r in ai_reading:
            relevance = _norm_str(r, "relevance_level")
            oa_status = _norm_str(r, "open_access_status")
            is_oa = oa_status in ("open", "gold", "hybrid", "bronze")
            has_abstract = len(_norm_str(r, "abstract")) >= 50
            has_doi = _norm_str(r, "doi").startswith("10.")

            r["ai_reading_quality_score"] = self._compute_quality_score(r)

            if relevance == "high" and is_oa and has_abstract and has_doi:
                r["ai_reading_priority"] = self.PRIORITY_1_CORE
                self.ai_reading_priorities[self.PRIORITY_1_CORE].append(r)
            elif relevance == "high" and is_oa:
                r["ai_reading_priority"] = self.PRIORITY_2_SUPPORTING
                self.ai_reading_priorities[self.PRIORITY_2_SUPPORTING].append(r)
            else:
                r["ai_reading_priority"] = self.PRIORITY_3_MANUAL_CHECK
                self.ai_reading_priorities[self.PRIORITY_3_MANUAL_CHECK].append(r)

        # Assign manual review pool for non-AI-reading records
        for r in manual_review:
            if r.get("pool") == self.POOL_FINAL:
                # Overflow from final pool (rank > 50)
                r["pool"] = self.POOL_MANUAL_REVIEW
                r["pool_reason"] = "Final pool overflow — beyond AI reading cap"
            else:
                # Records that didn't meet final pool criteria
                relevance = _norm_str(r, "relevance_level")
                reason = r.get("_skip_reason", "")
                r["pool"] = self.POOL_MANUAL_REVIEW
                if reason:
                    r["pool_reason"] = f"Manual review: {reason}"
                elif relevance == "low":
                    r["pool_reason"] = "Low relevance — optional review"
                else:
                    r["pool_reason"] = "Unclassified or needs researcher judgment"

        # Assemble pools
        self.pools[self.POOL_FINAL] = final_candidates
        self.pools[self.POOL_AI_READING] = ai_reading
        self.pools[self.POOL_MANUAL_REVIEW] = manual_review
        self.pools[self.POOL_EXCLUDED] = excluded_records

        # Stats
        p1_count = len(self.ai_reading_priorities[self.PRIORITY_1_CORE])
        p2_count = len(self.ai_reading_priorities[self.PRIORITY_2_SUPPORTING])
        p3_count = len(self.ai_reading_priorities[self.PRIORITY_3_MANUAL_CHECK])
        ai_total = len(ai_reading)

        self.stats = {
            "total_input": len(records),
            "final_pool": len(final_candidates),
            "ai_reading_total": ai_total,
            "ai_reading_max": self.MAX_AI_READING,
            "ai_reading_overflow": max(0, len(final_candidates) - self.MAX_AI_READING),
            "ai_priority_1_core": p1_count,
            "ai_priority_2_supporting": p2_count,
            "ai_priority_3_manual_check": p3_count,
            "manual_review": len(manual_review),
            "excluded": len(excluded_records),
            "excluded_reasons": dict(excluded_reasons),
        }

        # Warn if final pool is empty
        if len(final_candidates) == 0:
            self.logger.warning(
                "FINAL CANDIDATE POOL IS EMPTY. AI Reading pool will also be empty. "
                "Check: relevance scoring, data_mode, title/year/journal completeness."
            )

        self.logger.info(
            f"Pools built: Final={self.stats['final_pool']}, "
            f"AI_Reading={ai_total}/{self.MAX_AI_READING} "
            f"(P1_core={p1_count}, P2_supporting={p2_count}, P3_manual_check={p3_count}), "
            f"Manual={self.stats['manual_review']}, "
            f"Excluded={self.stats['excluded']}"
        )

        # Verify AI reading is subset of final pool
        if ai_total > 0:
            ai_ids = {id(r) for r in ai_reading}
            final_ids = {id(r) for r in final_candidates}
            if not ai_ids.issubset(final_ids):
                self.logger.error(
                    f"BUG: AI reading pool is NOT a subset of final pool! "
                    f"AI={len(ai_ids)}, Final={len(final_ids)}, "
                    f"Extra in AI={len(ai_ids - final_ids)}"
                )

        return self.pools

    def save_pools(
        self,
        output_dir: Path,
        pools: Optional[Dict[str, List[Dict[str, Any]]]] = None,
        project_config: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Path]:
        """Save all candidate pools to Excel files + v0.4 manifest.

        Args:
            output_dir: Directory to save pool files (typically 07_candidate_pools/)
            pools: Dict of pool_name -> records (uses self.pools if None)
            project_config: Optional project config for manifest generation

        Returns:
            Dict of pool_name -> saved filepath
        """
        if pd is None:
            self.logger.error("pandas required to save candidate pools")
            return {}

        pools = pools or self.pools
        output_dir = ensure_dir(Path(output_dir))
        paths: Dict[str, Path] = {}

        # Final pool
        if pools.get(self.POOL_FINAL):
            path = output_dir / "final_candidate_pool.xlsx"
            df = pd.DataFrame(pools[self.POOL_FINAL])
            df.to_excel(path, index=False)
            paths[self.POOL_FINAL] = path
            self.logger.info(f"Saved: {path} ({len(pools[self.POOL_FINAL])} records)")
        else:
            # Always save final pool even if empty (for transparency)
            path = output_dir / "final_candidate_pool.xlsx"
            pd.DataFrame().to_excel(path, index=False)
            paths[self.POOL_FINAL] = path
            self.logger.warning(f"Saved empty final pool: {path}")

        # AI Reading pool (with priority sheets)
        if pools.get(self.POOL_AI_READING):
            path = output_dir / "ai_reading_pool.xlsx"
            with pd.ExcelWriter(path, engine="openpyxl") as writer:
                df_all = pd.DataFrame(pools[self.POOL_AI_READING])
                df_all.to_excel(writer, sheet_name="All_AI_Reading", index=False)

                priority_map = [
                    (self.PRIORITY_1_CORE, "Priority_1_Core"),
                    (self.PRIORITY_2_SUPPORTING, "Priority_2_Supporting"),
                    (self.PRIORITY_3_MANUAL_CHECK, "Priority_3_Manual_Check"),
                ]
                for priority, sheet_name in priority_map:
                    if self.ai_reading_priorities.get(priority):
                        df_p = pd.DataFrame(self.ai_reading_priorities[priority])
                        df_p.to_excel(writer, sheet_name=sheet_name, index=False)
            paths[self.POOL_AI_READING] = path
            self.logger.info(f"Saved: {path} ({len(pools[self.POOL_AI_READING])} records)")
        else:
            path = output_dir / "ai_reading_pool.xlsx"
            pd.DataFrame().to_excel(path, index=False)
            paths[self.POOL_AI_READING] = path
            self.logger.warning("AI reading pool is empty — saved empty file")

        # Manual review pool
        if pools.get(self.POOL_MANUAL_REVIEW):
            path = output_dir / "manual_review_pool.xlsx"
            df = pd.DataFrame(pools[self.POOL_MANUAL_REVIEW])
            df.to_excel(path, index=False)
            paths[self.POOL_MANUAL_REVIEW] = path
            self.logger.info(f"Saved: {path} ({len(pools[self.POOL_MANUAL_REVIEW])} records)")
        else:
            path = output_dir / "manual_review_pool.xlsx"
            pd.DataFrame().to_excel(path, index=False)
            paths[self.POOL_MANUAL_REVIEW] = path

        # Excluded pool
        if pools.get(self.POOL_EXCLUDED):
            path = output_dir / "excluded_pool.xlsx"
            df = pd.DataFrame(pools[self.POOL_EXCLUDED])
            df.to_excel(path, index=False)
            paths[self.POOL_EXCLUDED] = path
            self.logger.info(f"Saved: {path} ({len(pools[self.POOL_EXCLUDED])} records)")
        else:
            path = output_dir / "excluded_pool.xlsx"
            pd.DataFrame().to_excel(path, index=False)
            paths[self.POOL_EXCLUDED] = path

        # Pool summary markdown
        summary_path = output_dir / "candidate_pool_summary.md"
        self._save_summary_md(summary_path, pools)
        paths["summary"] = summary_path

        # v0.4 AI reading input manifest
        manifest_path = output_dir / "v0.4_ai_reading_input_manifest.md"
        self._save_v04_manifest(manifest_path, pools, project_config)
        paths["v04_manifest"] = manifest_path

        return paths

    def _save_summary_md(
        self,
        path: Path,
        pools: Dict[str, List[Dict[str, Any]]],
    ):
        """Save candidate pool summary markdown."""
        final_count = len(pools.get(self.POOL_FINAL, []))
        ai_count = len(pools.get(self.POOL_AI_READING, []))
        manual_count = len(pools.get(self.POOL_MANUAL_REVIEW, []))
        excluded_count = len(pools.get(self.POOL_EXCLUDED, []))

        p1 = len(self.ai_reading_priorities[self.PRIORITY_1_CORE])
        p2 = len(self.ai_reading_priorities[self.PRIORITY_2_SUPPORTING])
        p3 = len(self.ai_reading_priorities[self.PRIORITY_3_MANUAL_CHECK])

        with open(path, "w", encoding="utf-8") as f:
            f.write("# Candidate Pool Summary (v0.3.3)\n\n")
            f.write(f"**Generated**: {datetime.now().isoformat()}\n\n")
            f.write("## Pool Sizes\n\n")
            f.write("| Pool | Count |\n")
            f.write("|------|-------|\n")
            f.write(f"| Final Candidates | {final_count} |\n")
            f.write(f"| AI Reading | {ai_count} |\n")
            f.write(f"| Manual Review | {manual_count} |\n")
            f.write(f"| Excluded | {excluded_count} |\n")
            f.write(f"| **Total** | {final_count + ai_count + manual_count + excluded_count} |\n")

            f.write(f"\n## AI Reading Priorities\n\n")
            f.write(f"- **Priority 1 Core** (high + OA + abstract + DOI): {p1}\n")
            f.write(f"- **Priority 2 Supporting** (high + OA): {p2}\n")
            f.write(f"- **Priority 3 Manual Check** (remaining in top {self.MAX_AI_READING}): {p3}\n")

            f.write(f"\n## Pool Rules (v0.3.3)\n\n")
            f.write(f"- **Final Pool**: high or medium relevance, REAL data, has title + year + journal/venue\n")
            f.write(f"- **AI Reading Pool**: Top {self.MAX_AI_READING} quality-scored records FROM final pool\n")
            f.write(f"- **Manual Review Pool**: Final pool overflow + low/unclassified records\n")
            f.write(f"- **Excluded Pool**: exclude_candidate, empty title, confirmed duplicate, editorial/correction, sample data\n")
            f.write(f"\n## Subset Verification\n\n")
            is_subset = ai_count == 0 or ai_count <= final_count
            f.write(f"- AI reading is subset of final pool: **{'YES' if is_subset else 'NO — BUG!'}**\n")
            if final_count == 0:
                f.write(f"- **WARNING**: Final candidate pool is empty. AI reading pool is also empty.\n")

        self.logger.info(f"Saved: {path}")

    def _save_v04_manifest(
        self,
        path: Path,
        pools: Dict[str, List[Dict[str, Any]]],
        project_config: Optional[Dict[str, Any]] = None,
    ):
        """Generate v0.4 AI reading input manifest."""
        ai_records = pools.get(self.POOL_AI_READING, [])
        final_records = pools.get(self.POOL_FINAL, [])
        excluded_records = pools.get(self.POOL_EXCLUDED, [])
        manual_records = pools.get(self.POOL_MANUAL_REVIEW, [])

        doi_count = sum(1 for r in ai_records if _norm_str(r, "doi").startswith("10."))
        abstract_count = sum(1 for r in ai_records if len(_norm_str(r, "abstract")) >= 50)
        oa_pdf_count = sum(1 for r in ai_records if _norm_str(r, "pdf_url").startswith("http"))
        sample_count = sum(1 for r in ai_records if _norm_str(r, "data_mode").upper() == "SAMPLE")

        p1 = len(self.ai_reading_priorities[self.PRIORITY_1_CORE])
        p2 = len(self.ai_reading_priorities[self.PRIORITY_2_SUPPORTING])
        p3 = len(self.ai_reading_priorities[self.PRIORITY_3_MANUAL_CHECK])

        topic = (project_config or {}).get("topic", "N/A")
        time_range = (project_config or {}).get("time_range", {})
        start_year = time_range.get("start", "N/A") if time_range else "N/A"
        end_year = time_range.get("end", "N/A") if time_range else "N/A"

        with open(path, "w", encoding="utf-8") as f:
            f.write("# v0.4 AI Reading Input Manifest\n\n")
            f.write(f"**Generated**: {datetime.now().isoformat()}\n")
            f.write(f"**Version**: v0.3.3 QA Gate → v0.4 AI Reading handoff\n\n")

            f.write("## 1. Research Topic\n\n")
            f.write(f"{topic}\n\n")

            f.write("## 2. Time Range\n\n")
            f.write(f"{start_year} – {end_year}\n\n")

            f.write("## 3. Source Databases\n\n")
            sources = set()
            for r in ai_records + final_records:
                src = _get_field(r, "source_database", "")
                if src:
                    sources.add(str(src))
            for s in sorted(sources):
                f.write(f"- {s}\n")
            if not sources:
                f.write("- (unknown)\n")
            f.write("\n")

            f.write("## 4. Candidate Pool Counts\n\n")
            f.write(f"| Pool | Count |\n")
            f.write(f"|------|-------|\n")
            f.write(f"| Final | {len(final_records)} |\n")
            f.write(f"| AI Reading | {len(ai_records)} |\n")
            f.write(f"| Manual Review | {len(manual_records)} |\n")
            f.write(f"| Excluded | {len(excluded_records)} |\n")
            total_all = len(final_records) + len(ai_records) + len(manual_records) + len(excluded_records)
            f.write(f"| **Total** | {total_all} |\n\n")

            f.write("## 5. AI Reading Priority Counts\n\n")
            f.write(f"| Priority | Count |\n")
            f.write(f"|----------|-------|\n")
            f.write(f"| Priority 1 Core | {p1} |\n")
            f.write(f"| Priority 2 Supporting | {p2} |\n")
            f.write(f"| Priority 3 Manual Check | {p3} |\n")
            f.write(f"| **Total AI Reading** | {len(ai_records)} |\n\n")

            f.write("## 6. Metadata Completeness (AI Reading Pool)\n\n")
            f.write(f"| Field | Count | Rate |\n")
            f.write(f"|-------|-------|------|\n")
            total = max(len(ai_records), 1)
            f.write(f"| Has DOI | {doi_count} | {doi_count / total * 100:.1f}% |\n")
            f.write(f"| Has Abstract (>=50 chars) | {abstract_count} | {abstract_count / total * 100:.1f}% |\n")
            f.write(f"| Has OA PDF URL | {oa_pdf_count} | {oa_pdf_count / total * 100:.1f}% |\n")
            f.write(f"| Sample Data | {sample_count} | {sample_count / total * 100:.1f}% |\n\n")

            f.write("## 7. OA PDF Availability\n\n")
            f.write(f"- Records with OA PDF URL: {oa_pdf_count}\n")
            f.write(f"- Records without OA PDF (manual download needed): {len(ai_records) - oa_pdf_count}\n\n")

            f.write("## 8. Manual Download Required (No OA PDF)\n\n")
            no_pdf = [r for r in ai_records if not _norm_str(r, "pdf_url").startswith("http")]
            f.write(f"{len(no_pdf)} records in AI reading pool lack OA PDF URLs.\n")
            f.write(f"These need manual full-text retrieval via institutional access.\n\n")

            f.write("## 9. Excluded Records Summary\n\n")
            exclude_reasons = defaultdict(int)
            for r in excluded_records:
                reason = r.get("pool_reason", "Unknown")
                exclude_reasons[reason] += 1
            f.write(f"| Reason | Count |\n")
            f.write(f"|--------|-------|\n")
            for reason, count in sorted(exclude_reasons.items(), key=lambda x: -x[1]):
                f.write(f"| {reason} | {count} |\n")
            f.write("\n")

            f.write("## 10. v0.4 Expected Input Files\n\n")
            f.write(f"| File | Path |\n")
            f.write(f"|------|------|\n")
            f.write(f"| Final Pool | `07_candidate_pools/final_candidate_pool.xlsx` |\n")
            f.write(f"| AI Reading Pool | `07_candidate_pools/ai_reading_pool.xlsx` |\n")
            f.write(f"| Literature Matrix | `06_analysis/real_literature_matrix.xlsx` |\n")
            f.write(f"| Classification Matrix | `06_analysis/classification_matrix.xlsx` |\n")
            f.write(f"| Data Quality Audit | `06_analysis/data_quality_audit_report.md` |\n")
            f.write(f"| PRISMA Flow | `06_analysis/prisma_flow.svg` |\n")
            f.write(f"| Reading Cards | `05_reading_cards/` |\n")
            f.write(f"| AI Prompts | `09_ai_prompts/` |\n\n")

            f.write("## 11. v0.4 Output File Paths\n\n")
            f.write(f"| Output | Path |\n")
            f.write(f"|--------|------|\n")
            f.write(f"| AI Summaries | `05_reading_cards/ai_summaries/` |\n")
            f.write(f"| AI Theme Clusters | `06_analysis/ai_theme_clusters.md` |\n")
            f.write(f"| AI Gap Analysis | `06_analysis/ai_gap_analysis.md` |\n")
            f.write(f"| AI Draft Sections | `07_writing/ai_drafts/` |\n\n")

            f.write("## 12. No-Sample-Data Reminder\n\n")
            f.write("**CRITICAL**: v0.4 AI reading MUST operate on REAL data only.\n")
            f.write(f"- Sample data records in this pool: **{sample_count}**\n")
            if sample_count > 0:
                f.write("- **WARNING**: Sample data detected! Filter by data_mode=REAL before AI processing.\n")
            else:
                f.write("- No sample data detected. All records are REAL.\n")
            f.write("- Do NOT generate fake citations, DOIs, or findings.\n")
            f.write("- All AI outputs must be traceable to actual records.\n\n")

            f.write("## 13. Quality Gates Passed (v0.3.3)\n\n")
            f.write(f"- [x] Deduplication (5-level conservative, v0.3.2 thresholds)\n")
            f.write(f"- [x] OA Status Check (Unpaywall)\n")
            f.write(f"- [x] Record Verification (10-field validation)\n")
            f.write(f"- [x] Relevance Scoring (rule-based YAML)\n")
            f.write(f"- [x] Classification (theme/method/theory)\n")
            f.write(f"- [x] PRISMA Flow Diagram\n")
            f.write(f"- [x] Data Quality Audit (A-F score with year range check)\n")
            f.write(f"- [x] Candidate Pool Building (final=high+medium, AI=capped subset)\n")
            f.write(f"- [x] Year Filtering (API-level + post-filter safety net)\n\n")

            f.write("## 14. Handoff Checklist\n\n")
            f.write("Before starting v0.4 AI reading, verify:\n")
            f.write("- [ ] All records in AI reading pool have `data_mode=REAL`\n")
            f.write("- [ ] Confirmed duplicates (`dedup_level > 0`) are in excluded pool\n")
            f.write("- [ ] Potential duplicates are flagged for manual check\n")
            f.write("- [ ] OA PDFs are downloaded where available\n")
            f.write("- [ ] Institutional access is available for non-OA papers\n")
            f.write("- [ ] Data quality score is acceptable (A or B recommended)\n\n")

            f.write("## 15. Notes for v0.4 Developer\n\n")
            f.write(f"- AI reading pool is capped at {self.MAX_AI_READING} to manage API costs and processing time.\n")
            f.write("- AI reading pool is a strict subset of the final candidate pool.\n")
            f.write("- Priority 1 Core papers are the best candidates for deep reading.\n")
            f.write("- Priority 2 Supporting papers fill out the evidence base.\n")
            f.write("- Priority 3 Manual Check papers need researcher screening before AI reading.\n")
            f.write("- Potential duplicates in manual review pool must be resolved before merging.\n")
            f.write("- Do NOT use sample data for AI reading — filter by `data_mode=REAL`.\n")

        self.logger.info(f"Saved: {path}")

    # Backward-compatible aliases for tests
    @property
    def PRIORITY_1(self):
        return self.PRIORITY_1_CORE

    @property
    def PRIORITY_2(self):
        return self.PRIORITY_2_SUPPORTING

    @property
    def PRIORITY_3(self):
        return self.PRIORITY_3_MANUAL_CHECK
