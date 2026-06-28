#!/usr/bin/env python3
"""
10-Record Trial Runner for Sustainable Industrial Design.
Bypasses the education-focused query builder and uses direct keyword queries.

Usage:
    python scripts/run_10_record_trial.py
"""

import json
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.project_manager import ProjectManager
from src.metadata_fetcher import MetadataFetcher
from src.deduplicator import Deduplicator
from src.verifier import Verifier
from src.relevance_scorer import RelevanceScorer
from src.classifier import Classifier
from src.prisma_builder import PRISMABuilder
from src.visualizer import Visualizer
from src.data_quality_auditor import DataQualityAuditor
from src.candidate_pool_builder import CandidatePoolBuilder
from src.full_text_acquisition_manager import FullTextAcquisitionManager
from src.utils import setup_logging, ensure_dir

# ── Topic Configuration ──────────────────────────────────────────────
TOPIC_KEYWORDS = (
    "sustainable product design, industrial design, product design, "
    "eco-design, ecodesign, design for sustainability, "
    "circular product design, lifecycle design, "
    "life cycle assessment, product-service system, "
    "repairability, durability, material circularity, "
    "sustainable materials, design for disassembly, design for longevity"
)

EXCLUDE_KEYWORDS = [
    "architecture", "urban planning", "urban design", "landscape",
    "building", "construction", "city", "regional planning",
    "civil engineering", "environmental engineering",
    "green building", "smart city",
]

TOPIC_LABEL = "Sustainable Industrial Design"
TOPIC_DISPLAY = "工业设计视角下的可持续设计"
REVIEW_TYPE = "Scoping Review"
LANGUAGE = "Bilingual"
START_YEAR = 2015
END_YEAR = 2026
MAX_RESULTS = 10
DATABASES = ["OpenAlex", "Crossref", "Semantic Scholar"]
FULL_TEXT_STRATEGY = "auto_downgrade"

logger = setup_logging("INFO")


def build_direct_queries():
    """Build database-specific queries without education-focused concept expansion.

    OpenAlex: uses structured AND groups (design concept AND sustainability concept)
    because OR-only queries with citation sorting pull in highly-cited medical/energy
    papers that tangentially mention single keywords.

    Crossref: uses broader OR query since Crossref relevance ranking works better.

    Semantic Scholar: uses focused query targeting design + sustainability.
    """
    # Concept groups for structured queries
    design_terms = (
        "industrial design", "product design", "eco-design", "ecodesign",
        "design for sustainability", "circular product design",
        "design for disassembly", "design for longevity",
    )
    sustainability_terms = (
        "sustainable product", "lifecycle design", "life cycle assessment",
        "product-service system", "material circularity",
        "sustainable materials", "repairability", "durability",
    )

    # OpenAlex: (design terms) AND (sustainability terms) — structured to avoid
    # the citation-sort problem where OR-only queries return medical papers
    oa_design = " OR ".join(f'"{t}"' for t in design_terms)
    oa_sustain = " OR ".join(f'"{t}"' for t in sustainability_terms)
    openalex_query = f"({oa_design}) AND ({oa_sustain})"[:500]

    # Crossref: broader OR query (Crossref relevance ranking handles this well)
    crossref_query = TOPIC_KEYWORDS.replace(",", " OR ")

    # Semantic Scholar: focused phrase search
    ss_query = '"sustainable product design" OR "eco-design" OR "circular product design" OR "industrial design sustainability" OR "design for sustainability" OR "product lifecycle design"'

    return {
        "OpenAlex": openalex_query,
        "Crossref": crossref_query,
        "Semantic_Scholar": ss_query,
    }


def flag_exclude_keywords(records, exclude_words):
    """Flag records whose title/abstract contains exclude keywords (for drift analysis).
    Records are NOT removed — only flagged for reporting."""
    flagged = []
    for r in records:
        title = (r.get("title") or "").lower()
        abstract = (r.get("abstract") or "").lower()
        keywords = (r.get("keywords") or "").lower()
        combined = f"{title} {abstract} {keywords}"
        hit = False
        for ew in exclude_words:
            if ew.lower() in combined:
                r["_exclude_keyword_hit"] = ew
                hit = True
                break
        if hit:
            flagged.append(r)
    return records, flagged


def main():
    print()
    print("=" * 70)
    print("  10-RECORD TRIAL — Sustainable Industrial Design")
    print("  工业设计视角下的可持续设计")
    print("=" * 70)
    print(f"  Keywords: {TOPIC_KEYWORDS[:120]}...")
    print(f"  Exclude: {', '.join(EXCLUDE_KEYWORDS[:5])}...")
    print(f"  Review: {REVIEW_TYPE} | Language: {LANGUAGE}")
    print(f"  Years: {START_YEAR}-{END_YEAR} | Max/source: {MAX_RESULTS}")
    print(f"  Databases: {DATABASES}")
    print(f"  FT Strategy: {FULL_TEXT_STRATEGY}")
    print("=" * 70)
    print()

    # ── Step 1: Create project ─────────────────────────────────────
    print("Step 1/10: Creating project...")
    pm = ProjectManager()

    from src.utils import get_project_root
    root = get_project_root()

    config = {
        "topic": TOPIC_LABEL,
        "language": LANGUAGE,
        "review_type": REVIEW_TYPE,
        "time_range": {"start": START_YEAR, "end": END_YEAR},
        "databases": DATABASES,
        "generate_cn_template": True,
        "generate_en_template": True,
        "full_text_strategy": FULL_TEXT_STRATEGY,
        "download_oa": True,
        "enable_full_text_acquisition": True,
        "topic_preset": TOPIC_DISPLAY,
        "preset_keywords": TOPIC_KEYWORDS,
        "preset_exclude_keywords": ", ".join(EXCLUDE_KEYWORDS),
        "max_results": MAX_RESULTS,
    }
    project_dir = pm.create_project(config)
    print(f"  Project: {project_dir.name}")
    print(f"  Path: {project_dir}")
    print()

    # ── Step 2: Build queries ──────────────────────────────────────
    print("Step 2/10: Building direct search queries...")
    queries = build_direct_queries()
    for db, q in queries.items():
        print(f"  {db}: {q[:120]}...")
    print()

    # ── Step 3: Fetch metadata from all 3 sources ─────────────────
    print("Step 3/10: Fetching REAL metadata from APIs...")
    fetcher = MetadataFetcher()
    all_records = []
    api_stats = {}

    for db in DATABASES:
        query = queries.get(db, queries.get("OpenAlex", ""))
        try:
            if db == "OpenAlex":
                records = fetcher.fetch_openalex(
                    query=query, max_results=MAX_RESULTS,
                    project_dir=project_dir,
                    start_year=START_YEAR, end_year=END_YEAR,
                )
            elif db == "Crossref":
                records = fetcher.fetch_crossref(
                    query=query, max_results=MAX_RESULTS,
                    project_dir=project_dir,
                    start_year=START_YEAR, end_year=END_YEAR,
                )
            elif db == "Semantic Scholar":
                records = fetcher.fetch_semantic_scholar(
                    query=query, max_results=MAX_RESULTS,
                    project_dir=project_dir,
                    start_year=START_YEAR, end_year=END_YEAR,
                )
            else:
                records = []

            for r in records:
                r["data_mode"] = "REAL"
                r["retrieval_status"] = "OK"
            all_records.extend(records)
            api_stats[db] = {"status": "OK", "count": len(records)}
            print(f"  {db}: {len(records)} records (OK)")
        except Exception as e:
            api_stats[db] = {"status": "FAILED", "count": 0, "error": str(e)}
            print(f"  {db}: FAILED — {e}")

    total_before_dedup = len(all_records)
    print(f"  Total before dedup: {total_before_dedup}")
    print()

    if not all_records:
        print("ERROR: Zero records returned. Aborting trial.")
        print("Check network connection, API availability, or search terms.")
        return project_dir

    # ── Step 4: Dedup ─────────────────────────────────────────────
    print("Step 4/10: Deduplicating...")
    dedup = Deduplicator()
    cleaned = dedup.clean_records(all_records)
    unique_records, duplicates, dup_report = dedup.deduplicate(cleaned)
    dedup.save_results(project_dir, unique_records, duplicates, prefix="trial_")
    print(f"  Unique: {len(unique_records)} | Duplicates removed: {len(duplicates)}")
    if dedup.stats:
        for k, v in dedup.stats.items():
            if v:
                print(f"    {k}: {v}")
    print()

    # ── Step 5: Year filter ───────────────────────────────────────
    print("Step 5/10: Year range filter (safety net)...")
    in_range = []
    out_of_range = []
    for r in unique_records:
        year = r.get("year")
        try:
            y = int(year) if year is not None else None
        except (ValueError, TypeError):
            y = None
        if y is None:
            in_range.append(r)
        elif y < START_YEAR:
            r["_year_filter_skip"] = f"year={y} < start={START_YEAR}"
            out_of_range.append(r)
        elif y > END_YEAR:
            r["_year_filter_skip"] = f"year={y} > end={END_YEAR}"
            out_of_range.append(r)
        else:
            in_range.append(r)

    unique_records = in_range
    print(f"  In range: {len(in_range)} | Out of range: {len(out_of_range)}")
    # Save out-of-range
    if out_of_range:
        import pandas as pd
        clean_dir = project_dir / "03_metadata_cleaned"
        ensure_dir(clean_dir)
        pd.DataFrame(out_of_range).to_excel(
            clean_dir / "out_of_range_records.xlsx", index=False
        )
    print()

    # ── Step 6: Exclude keyword flagging (drift analysis) ─────────
    print("Step 6/10: Flagging exclude keyword matches (for drift analysis)...")
    unique_records, exclude_flagged = flag_exclude_keywords(unique_records, EXCLUDE_KEYWORDS)
    print(f"  Total records: {len(unique_records)}")
    print(f"  Flagged by exclude keywords: {len(exclude_flagged)}")
    print()

    # ── Step 7: Verify, Score, Classify ───────────────────────────
    print("Step 7/10: Verify + Relevance + Classify...")
    verifier = Verifier()
    unique_records = verifier.verify_all(unique_records)
    verifier.generate_report(project_dir)

    relevance_scorer = RelevanceScorer()
    unique_records = relevance_scorer.score_all(unique_records)
    relevance_scorer.generate_report(project_dir)
    relevance_scorer.save_results(unique_records, project_dir, prefix="trial_")

    classifier = Classifier()
    unique_records = classifier.classify_all(unique_records)
    classifier.generate_report(project_dir)
    classifier.build_classification_matrix(unique_records, project_dir, prefix="trial_")

    rel_stats = relevance_scorer.stats
    print(f"  Relevance: H={rel_stats.get('high',0)} M={rel_stats.get('medium',0)} L={rel_stats.get('low',0)} X={rel_stats.get('exclude_candidate',0)}")
    print(f"  Verified: {verifier.stats.get('verified_basic', 0)}")
    print()

    # ── Step 8: PRISMA + Candidate Pools ─────────────────────────
    print("Step 8/10: PRISMA + Candidate Pools...")
    dedup_stats = {
        "total_input": total_before_dedup,
        "total_duplicates": len(duplicates),
        "unique_output": len(unique_records),
    }
    prisma = PRISMABuilder()
    prisma.build_prisma(unique_records, project_dir, dedup_stats=dedup_stats,
                        search_log=[], prefix="trial_")

    pool_builder = CandidatePoolBuilder()
    pool_builder.build_pools(unique_records, dedup_stats=dedup_stats)
    pools_dir = project_dir / "07_candidate_pools"
    pool_builder.save_pools(pools_dir, project_config=config)

    pool_stats = pool_builder.stats
    print(f"  Final pool: {pool_stats.get('final_pool', 0)}")
    print(f"  AI reading pool: {pool_stats.get('ai_reading_total', 0)}")
    print(f"  Manual review: {pool_stats.get('manual_review', 0)}")
    print(f"  Excluded: {pool_stats.get('excluded', 0)}")
    print()

    # ── Step 9: Full Text Acquisition ─────────────────────────────
    print("Step 9/10: Full-text acquisition (legal OA only)...")
    try:
        ft_manager = FullTextAcquisitionManager(project_dir)
        ft_results = ft_manager.run_full_acquisition(unique_records)
        ft_stats = ft_manager.stats if hasattr(ft_manager, 'stats') else {}
        print(f"  Full text downloaded: {ft_stats.get('full_text_downloaded', 0)}")
        print(f"  Full text URL available: {ft_stats.get('full_text_url_available', 0)}")
        print(f"  Abstract only: {ft_stats.get('abstract_only', 0)}")
        print(f"  Metadata only: {ft_stats.get('metadata_only', 0)}")
        print(f"  Inaccessible: {ft_stats.get('inaccessible_full_text', 0)}")
    except Exception as e:
        print(f"  FT acquisition: error — {e}")
        ft_stats = {}
    print()

    # ── Step 10: Data Quality Audit ───────────────────────────────
    print("Step 10/10: Data quality audit...")
    year_filter_config = {
        "requested_start": START_YEAR,
        "requested_end": END_YEAR,
        "out_of_range_count": len(out_of_range),
        "out_of_range_file": "03_metadata_cleaned/out_of_range_records.xlsx",
    }
    auditor = DataQualityAuditor()
    audit_report = auditor.audit(unique_records, year_filter_config)
    audit_dir = project_dir / "06_analysis"
    auditor.save_report(audit_report, audit_dir)
    auditor.save_xlsx(audit_report, audit_dir)
    audit_stats = auditor.stats
    print(f"  Quality score: {audit_stats.get('overall_quality_score', '?')}")
    print()

    # ══════════════════════════════════════════════════════════════
    # COLLECT ALL STATISTICS
    # ══════════════════════════════════════════════════════════════

    # DOI stats
    doi_valid = sum(1 for r in unique_records if r.get("doi"))
    doi_missing = len(unique_records) - doi_valid

    # Year range
    years = [r.get("year") for r in unique_records if r.get("year") is not None]
    actual_year_min = min(years) if years else None
    actual_year_max = max(years) if years else None

    # Sample data check
    sample_count = sum(1 for r in unique_records if r.get("data_mode") == "SAMPLE")

    # API stats
    oa_returned = api_stats.get("OpenAlex", {}).get("count", 0)
    cr_returned = api_stats.get("Crossref", {}).get("count", 0)
    ss_returned = api_stats.get("Semantic Scholar", {}).get("count", 0)
    api_failed = sum(1 for v in api_stats.values() if v.get("status") == "FAILED")

    # Relevance distribution
    rel_high = rel_stats.get("high", 0)
    rel_medium = rel_stats.get("medium", 0)
    rel_low = rel_stats.get("low", 0)
    rel_exclude = rel_stats.get("exclude_candidate", 0)

    # FT stats
    ft_downloaded = ft_stats.get("full_text_downloaded", 0)
    ft_url_available = ft_stats.get("full_text_url_available", 0)
    ft_abstract_only = ft_stats.get("abstract_only", 0)
    ft_metadata_only = ft_stats.get("metadata_only", 0)
    ft_inaccessible = ft_stats.get("inaccessible_full_text", 0)

    # ── Direction drift check ────────────────────────────────────
    print("=" * 70)
    print("  DIRECTION DRIFT CHECK")
    print("=" * 70)

    industrial_keywords = [
        "industrial design", "product design", "eco-design", "ecodesign",
        "sustainable design", "circular design", "circular product",
        "lifecycle", "life cycle", "product-service", "repairability",
        "durability", "material circularity", "sustainable material",
        "design for disassembly", "design for longevity",
        "design for sustainability", "product develop",
    ]
    drift_keywords = [
        "architecture", "urban planning", "urban design", "landscape",
        "building", "construction", "city", "regional planning",
        "civil engineering", "environmental engineering",
        "green building", "smart city",
    ]

    direction_results = []
    for i, r in enumerate(unique_records):
        title = (r.get("title") or "").lower()
        abstract = (r.get("abstract") or "").lower()
        keywords = (r.get("keywords") or "").lower()
        journal = (r.get("journal") or "").lower()
        combined = f"{title} {abstract} {keywords} {journal}"

        is_industrial = any(kw in combined for kw in industrial_keywords)
        is_drift = any(kw in combined for kw in drift_keywords)
        exclude_hit = r.get("_exclude_keyword_hit", "")

        if is_drift and not is_industrial:
            direction = "DRIFT"
        elif is_drift and is_industrial:
            direction = "MIXED"
        elif is_industrial:
            direction = "ON_TOPIC"
        else:
            direction = "UNCLEAR"

        direction_results.append({
            "index": i + 1,
            "title": r.get("title", ""),
            "year": r.get("year"),
            "journal": r.get("journal", ""),
            "source_database": r.get("source_database", ""),
            "doi": r.get("doi", ""),
            "relevance": r.get("relevance_level", r.get("_relevance", "?")),
            "direction": direction,
            "exclude_hit": exclude_hit,
            "acquisition_status": r.get("full_text_acquisition_status", r.get("open_access_status", "unknown")),
        })

    drift_count = sum(1 for d in direction_results if d["direction"] == "DRIFT")
    on_topic_count = sum(1 for d in direction_results if d["direction"] == "ON_TOPIC")
    mixed_count = sum(1 for d in direction_results if d["direction"] == "MIXED")
    unclear_count = sum(1 for d in direction_results if d["direction"] == "UNCLEAR")
    total_checked = len(direction_results)
    drift_rate = drift_count / max(total_checked, 1)

    print(f"  ON_TOPIC (industrial/product/eco/circular design): {on_topic_count}")
    print(f"  MIXED (both industrial + drift keywords): {mixed_count}")
    print(f"  DRIFT (architecture/urban/landscape/building): {drift_count}")
    print(f"  UNCLEAR: {unclear_count}")
    print(f"  Drift rate: {drift_rate:.1%}")
    print()

    # ── Decision logic ────────────────────────────────────────────
    if sample_count > 0:
        recommendation = "NOT_READY"
        reason = f"Sample data detected (count={sample_count})"
    elif api_failed >= len(DATABASES):
        recommendation = "NOT_READY"
        reason = f"All APIs failed ({api_failed}/{len(DATABASES)})"
    elif total_before_dedup == 0:
        recommendation = "NOT_READY"
        reason = "Zero records returned from all sources"
    elif drift_rate > 0.30:
        recommendation = "ADJUST_QUERY_FIRST"
        reason = f"Drift rate {drift_rate:.1%} exceeds 30% threshold"
    elif on_topic_count < 6:
        recommendation = "ADJUST_QUERY_FIRST"
        reason = f"Only {on_topic_count}/10 relevant to industrial/product design"
    else:
        recommendation = "PROCEED_TO_100_RECORD_TRIAL"
        reason = (
            f"sample_data=0, years in range, drift={drift_rate:.1%} <=30%, "
            f"{on_topic_count}/{total_checked} on-topic"
        )

    print(f"  DECISION: {recommendation}")
    print(f"  Reason: {reason}")
    print()

    # ══════════════════════════════════════════════════════════════
    # GENERATE OUTPUT FILES
    # ══════════════════════════════════════════════════════════════
    report_dir = project_dir / "00_trial_reports"
    ensure_dir(report_dir)

    # ── trial_decision.json ───────────────────────────────────────
    decision = {
        "trial_topic": TOPIC_DISPLAY,
        "max_results": MAX_RESULTS,
        "sample_data_count": sample_count,
        "direction_drift_count": drift_count,
        "direction_drift_rate": round(drift_rate, 3),
        "final_candidate_pool": pool_stats.get("final_pool", len(unique_records)),
        "ai_reading_pool": pool_stats.get("ai_reading_total", 0),
        "full_text_available_count": ft_downloaded + ft_url_available,
        "abstract_only_count": ft_abstract_only,
        "metadata_only_count": ft_metadata_only,
        "recommendation": recommendation,
        "main_reason": reason,
    }
    decision_path = report_dir / "sustainable_industrial_design_10_record_trial_decision.json"
    with open(decision_path, "w", encoding="utf-8") as f:
        json.dump(decision, f, ensure_ascii=False, indent=2)
    print(f"  Saved: {decision_path}")

    # ── trial_table.xlsx ──────────────────────────────────────────
    try:
        import pandas as pd
        df = pd.DataFrame(direction_results)
        table_path = report_dir / "sustainable_industrial_design_10_record_trial_table.xlsx"
        df.to_excel(table_path, index=False)
        print(f"  Saved: {table_path}")
    except Exception as e:
        print(f"  XLSX save failed: {e}")

    # ── trial_report.md ───────────────────────────────────────────
    report = f"""# Sustainable Industrial Design — 10 Record Trial Report

**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Project**: `{project_dir.name}`
**Topic**: {TOPIC_DISPLAY}

---

## 1. Retrieval Summary

| Metric | Value |
|--------|-------|
| OpenAlex returned | {oa_returned} |
| Crossref returned | {cr_returned} |
| Semantic Scholar returned | {ss_returned} |
| API failed / rate limited | {api_failed} |
| Total before dedup | {total_before_dedup} |
| Duplicates removed | {len(duplicates)} |
| Final after dedup | {len(unique_records)} |
| Sample data count | {sample_count} |

## 2. Data Validity

| Metric | Value |
|--------|-------|
| DOI valid | {doi_valid} |
| DOI missing | {doi_missing} |
| Requested year range | {START_YEAR}–{END_YEAR} |
| Actual year range | {actual_year_min}–{actual_year_max} |
| Out of range records | {len(out_of_range)} |
| Verified records | {verifier.stats.get('verified_basic', 0)} |

## 3. Candidate Pool

| Metric | Value |
|--------|-------|
| Final candidate pool | {pool_stats.get('final_pool', len(unique_records))} |
| AI reading pool | {pool_stats.get('ai_reading_total', 0)} |
| Relevance: High / Medium / Low / Exclude | {rel_high} / {rel_medium} / {rel_low} / {rel_exclude} |
| Manual review pool | {pool_stats.get('manual_review', 0)} |
| Excluded pool | {pool_stats.get('excluded', 0)} |

## 4. Full-Text Acquisition (Legal OA Only)

| Metric | Value |
|--------|-------|
| Full text downloaded | {ft_downloaded} |
| Full text URL available | {ft_url_available} |
| Abstract only | {ft_abstract_only} |
| Metadata only | {ft_metadata_only} |
| Inaccessible full text | {ft_inaccessible} |

## 5. Direction Drift Check

| Category | Count |
|----------|-------|
| ON_TOPIC (industrial/product/eco/circular design) | {on_topic_count} |
| MIXED (industrial + drift keywords) | {mixed_count} |
| DRIFT (architecture/urban/landscape/building) | {drift_count} |
| UNCLEAR | {unclear_count} |
| **Drift rate** | **{drift_rate:.1%}** |

### Exclude keywords used
{chr(10).join(f"- {kw}" for kw in EXCLUDE_KEYWORDS)}

## 6. Top 10 Records

| # | Title | Year | Journal | Source | DOI | Relevance | Direction | FT Status |
|---|-------|------|---------|--------|-----|-----------|-----------|-----------|
"""
    for d in direction_results:
        ft_status = d.get("acquisition_status", "unknown")
        report += f"| {d['index']} | {d['title'][:80]} | {d['year']} | {d['journal'][:40]} | {d['source_database']} | {d['doi'][:30]} | {d['relevance']} | {d['direction']} | {ft_status} |\n"

    report += f"""
## 7. Decision

**{recommendation}**

{reason}

### Judgment criteria applied:
- sample data count = {sample_count} {"✓" if sample_count == 0 else "✗"}
- actual year range {actual_year_min}–{actual_year_max} within {START_YEAR}–{END_YEAR} {"✓" if actual_year_min and actual_year_min >= START_YEAR and actual_year_max and actual_year_max <= END_YEAR else "✗"}
- drift rate {drift_rate:.1%} {"≤ 30% ✓" if drift_rate <= 0.30 else "> 30% ✗"}
- on-topic records {on_topic_count}/{total_checked} {"≥ 6/10 ✓" if on_topic_count >= 6 else "< 6/10 ✗"}

---
*Generated by Design Review Workflow v0.4.7 — 10-Record Trial Runner*
"""
    report_path = report_dir / "sustainable_industrial_design_10_record_trial_report.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"  Saved: {report_path}")

    # ══════════════════════════════════════════════════════════════
    # FINAL SUMMARY
    # ══════════════════════════════════════════════════════════════
    print()
    print("=" * 70)
    print("  TRIAL COMPLETE")
    print("=" * 70)
    print(f"  Decision: {recommendation}")
    print(f"  Drift rate: {drift_rate:.1%} ({drift_count}/{total_checked})")
    print(f"  Project: {project_dir}")
    print(f"  Reports: {report_dir}")
    print("=" * 70)

    return project_dir


if __name__ == "__main__":
    main()
