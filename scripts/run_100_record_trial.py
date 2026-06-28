#!/usr/bin/env python3
"""
100-Record Trial Runner for Sustainable Industrial Design (v0.4.8).

Reads the YAML preset config, builds AND-structured queries, fetches from
3 sources with tuned per-source limits, applies strict topic filtering on
OpenAlex results, and generates a comprehensive trial report.

Usage:
    python scripts/run_100_record_trial.py

The script reads config/presets/sustainable_industrial_design.yaml for all
parameters and writes results to a timestamped project directory.
"""

import json
import sys
import time
import yaml
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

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
from src.utils import setup_logging, ensure_dir, get_project_root

# ---------------------------------------------------------------------------
# Config loading
# ---------------------------------------------------------------------------

PRESET_PATH = (
    Path(__file__).resolve().parent.parent
    / "config" / "presets" / "sustainable_industrial_design.yaml"
)

logger = setup_logging("INFO")


def load_preset() -> Dict[str, Any]:
    """Load the YAML preset configuration."""
    with open(PRESET_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


# ---------------------------------------------------------------------------
# Query builder — reads keyword groups from YAML and builds source queries
# ---------------------------------------------------------------------------

def build_queries(preset: Dict[str, Any]) -> Dict[str, str]:
    """Build database-specific queries from YAML keyword groups.

    Logic: (Group A terms) AND (Group B terms OR Group C terms)

    Returns dict with keys: OpenAlex, Crossref, Semantic_Scholar
    """
    groups = preset["keyword_groups"]
    a_terms = groups["A_industrial_product_design"]["terms"]
    b_terms = groups["B_sustainable_design"]["terms"]
    c_terms = groups["C_circular_design"]["terms"]

    # ── OpenAlex: AND-structured (keep under ~400 chars to avoid 500) ──
    # Use only the most selective terms — OpenAlex has a search param limit
    oa_a = ["industrial design", "product design", "eco-design", "ecodesign",
            "design for sustainability", "design engineering"]
    oa_bc = ["sustainable design", "life cycle assessment", "circular economy",
             "product-service system", "design for disassembly", "circular design",
             "design for environment", "life cycle design"]
    a_part = " OR ".join(f'"{t}"' for t in oa_a)
    bc_part = " OR ".join(f'"{t}"' for t in oa_bc)
    openalex_query = f"({a_part}) AND ({bc_part})"

    # ── Crossref: OR-based, relevance-sorted ─────────────────────
    all_terms = a_terms + b_terms + c_terms
    # Deduplicate while preserving order
    seen = set()
    unique_terms = []
    for t in all_terms:
        tl = t.lower()
        if tl not in seen:
            seen.add(tl)
            unique_terms.append(t)
    crossref_query = " OR ".join(f'"{t}"' for t in unique_terms)

    # ── Semantic Scholar: focused phrase query ────────────────────
    ss_phrases = [
        '"sustainable product design"',
        '"industrial design" sustainability',
        '"eco-design" product',
        '"circular product design"',
        '"design for sustainability"',
        '"product lifecycle design"',
        '"design for disassembly"',
        '"product-service system" design',
    ]
    ss_query = " OR ".join(ss_phrases)

    return {
        "OpenAlex": openalex_query,
        "Crossref": crossref_query,
        "Semantic_Scholar": ss_query,
    }


# ---------------------------------------------------------------------------
# OpenAlex post-fetch topic filter
# ---------------------------------------------------------------------------

DESIGN_ANCHOR_TERMS = [
    "industrial design", "product design", "eco-design", "ecodesign",
    "circular product design", "design for sustainability",
    "lifecycle design", "life cycle design", "sustainable product design",
    "design for disassembly", "design for longevity", "design for repair",
    "product-service system", "design engineering", "design process",
    "design research", "product redesign", "product development",
    "product family design", "product family architecture",
    "product architecture", "design method", "product life",
    "sustainable product", "circular economy", "product-service",
]

MEDICAL_JOURNALS = [
    "lancet", "european heart journal", "new england journal",
    "jama", "bmj", "circulation", "blood", "neurology",
    "pediatrics", "obstetrics", "ophthalmology", "oncology",
    "immunology", "mammalogy", "clinical nutrition",
    "public health nutrition", "oxidative medicine",
]

CHEMISTRY_AGRICULTURE_JOURNALS = [
    "energy & environmental science", "advanced materials",
    "nature reviews materials", "materials today",
    "journal of cleaner production", "resources conservation",
    "bioresource technology", "industrial crops",
    "agricultural", "agronomy", "soil",
]


def openalex_topic_filter(records: List[Dict]) -> Tuple[List[Dict], List[Dict]]:
    """Post-fetch topic filter for OpenAlex results.

    Rules:
    1. Title or abstract must contain ≥1 design anchor term
    2. If title has zero design keywords → demote to manual_review
    3. If journal is medical/clinical/chemistry/agriculture → exclude

    Returns: (passed, excluded)
    """
    passed = []
    excluded = []
    for r in records:
        title = (r.get("title") or "").lower()
        abstract = (r.get("abstract") or "").lower()
        journal = (r.get("journal") or "").lower()
        combined = f"{title} {abstract}"

        # Rule 3: journal-based exclude
        is_medical = any(mj in journal for mj in MEDICAL_JOURNALS)
        is_chem_agri = any(cj in journal for cj in CHEMISTRY_AGRICULTURE_JOURNALS)
        if is_medical or is_chem_agri:
            r["_openalex_filter_result"] = "excluded_journal"
            excluded.append(r)
            continue

        # Rule 1: must contain a design anchor term
        has_design_anchor = any(term in combined for term in DESIGN_ANCHOR_TERMS)
        has_design_in_title = any(term in title for term in DESIGN_ANCHOR_TERMS)

        if not has_design_anchor:
            r["_openalex_filter_result"] = "excluded_no_design_anchor"
            excluded.append(r)
        elif not has_design_in_title:
            # Rule 2: abstract has design term but title doesn't
            r["_openalex_filter_result"] = "demoted_manual_review"
            r["_needs_manual_review"] = True
            passed.append(r)
        else:
            r["_openalex_filter_result"] = "passed"
            passed.append(r)

    return passed, excluded


# ---------------------------------------------------------------------------
# Exclusion keyword strict filter (unlike 10-record trial which only flagged)
# ---------------------------------------------------------------------------

def apply_strict_exclusions(
    records: List[Dict], preset: Dict[str, Any]
) -> Tuple[List[Dict], List[Dict]]:
    """Apply exclusion keywords as a strict filter.

    Exclusion keywords are checked against TITLE ONLY (not abstract) to avoid
    false positives from example materials (e.g. "cement" in a circular economy
    paper's abstract), case studies, or methodology descriptions.

    A record is excluded if:
    1. Title matches an exclusion keyword
    2. Title does NOT contain a compensating design-context term

    Returns: (kept, excluded)
    """
    exclusion_config = preset.get("exclusion_keywords", {})
    all_exclusions = {}
    for category, terms in exclusion_config.items():
        for t in terms:
            all_exclusions[t.lower()] = category

    kept = []
    excluded = []
    for r in records:
        title = (r.get("title") or "").lower()

        # Check for exclusion keyword hits IN TITLE ONLY
        hit_category = None
        hit_term = None
        for term, cat in all_exclusions.items():
            if term in title:
                hit_category = cat
                hit_term = term
                break

        if hit_term is None:
            kept.append(r)
            continue

        # Check for compensating design context in title
        has_design_in_title = any(
            term in title for term in DESIGN_ANCHOR_TERMS
        )
        if has_design_in_title:
            r["_exclusion_override"] = f"design_in_title_overrides_{hit_term}"
            kept.append(r)
        else:
            r["_exclusion_filter"] = f"{hit_category}:{hit_term}"
            excluded.append(r)

    return kept, excluded


# ---------------------------------------------------------------------------
# Improved relevance scoring (v0.4.8 — topic-specific)
# ---------------------------------------------------------------------------

def improved_relevance_score(record: Dict) -> Tuple[int, str, str]:
    """Score a record's relevance using v0.4.8 sustainable industrial design rules.

    Returns: (score, level, notes)
    """
    title = (record.get("title") or "").lower()
    abstract = (record.get("abstract") or "").lower()
    journal = (record.get("journal") or "").lower()
    combined = f"{title} {abstract}"

    score = 0
    reasons = []

    # ── High-relevance patterns ──────────────────────────────────
    high_title_terms = [
        "product design", "industrial design", "eco-design", "ecodesign",
        "circular product design", "design for sustainability",
        "sustainable product design", "lifecycle design", "life cycle design",
    ]
    if any(t in title for t in high_title_terms):
        score += 5
        reasons.append("title_design_sustainability")

    # Title/abstract combo
    design_terms = [
        "product design", "industrial design", "design engineering",
        "design process", "design research", "design methodology",
        "product develop", "product redesign",
    ]
    sustainability_terms = [
        "sustainable", "sustainability", "circular", "eco-design",
        "ecodesign", "lifecycle", "life cycle", "product-service",
        "repair", "durability", "disassembly", "remanufacturing",
        "material circularity", "green design",
    ]
    has_design = any(t in combined for t in design_terms)
    has_sustainability = any(t in combined for t in sustainability_terms)
    if has_design and has_sustainability:
        score += 3
        reasons.append("combo_design_sustainability")

    # Design journal bonus
    design_journals = [
        "design studies", "design journal", "international journal of design",
        "journal of engineering design", "journal of design research",
        "design issues", "design science", "co-design",
        "design principles", "archives of design research",
        "design management", "design and culture", "she ji",
        "proceedings of the design society",
    ]
    is_design_journal = any(dj in journal for dj in design_journals)
    if is_design_journal and has_sustainability:
        score += 3
        reasons.append("design_journal_sustainability")

    # ── Medium-relevance patterns ─────────────────────────────────
    if not reasons:  # only if not already scored higher
        if has_design:
            score += 2
            reasons.append("design_term_in_text")
        if has_sustainability:
            score += 1
            reasons.append("sustainability_term_in_text")

    # PSS / durability / repair adjacent
    pss_terms = [
        "product-service", "repairability", "durability",
        "design for disassembly", "design for longevity",
        "design for remanufacturing", "design for repair",
    ]
    if any(t in combined for t in pss_terms):
        score += 1
        reasons.append("pss_durability_adjacent")

    # ── Penalties ────────────────────────────────────────────────
    # Architecture/urban
    arch_terms = [
        "architecture", "urban planning", "urban design",
        "building design", "construction", "landscape architecture",
    ]
    if any(t in combined for t in arch_terms) and not has_design:
        score -= 3
        reasons.append("penalty_architecture")

    # Medical/clinical
    medical_terms = [
        "clinical", "patient", "disease", "therapy", "surgery",
        "diagnosis", "dementia", "pharmaceutical",
    ]
    if any(t in combined for t in medical_terms):
        score -= 4
        reasons.append("penalty_medical")

    # Pure materials/chemistry (without design context)
    chemistry_terms = [
        "lithium-ion", "battery electrode", "electrocatalysis",
        "photocatalysis", "ammonia synthesis",
    ]
    if any(t in combined for t in chemistry_terms):
        score -= 4
        reasons.append("penalty_chemistry")

    # ── Determine level ──────────────────────────────────────────
    if score >= 5:
        level = "high"
    elif score >= 2:
        level = "medium"
    elif score >= 0:
        level = "low"
    else:
        level = "exclude"

    return score, level, "; ".join(reasons) if reasons else "no_match"


def apply_improved_scoring(records: List[Dict]) -> List[Dict]:
    """Apply v0.4.8 improved relevance scoring to all records."""
    stats = {"high": 0, "medium": 0, "low": 0, "exclude": 0}
    for r in records:
        score, level, notes = improved_relevance_score(r)
        r["Relevance_Score"] = score
        r["Relevance_Level"] = level
        r["Screening_Notes"] = notes
        stats[level] = stats.get(level, 0) + 1
    return records, stats


# ---------------------------------------------------------------------------
# Direction drift analysis (v0.4.8 expanded categories)
# ---------------------------------------------------------------------------

def analyze_drift(records: List[Dict], preset: Dict[str, Any]) -> List[Dict]:
    """Analyze direction drift using YAML-configured categories."""
    drift_config = preset.get("drift_detection", {}).get("categories", {})

    industrial_keywords = [
        "industrial design", "product design", "eco-design", "ecodesign",
        "sustainable design", "circular design", "circular product",
        "lifecycle", "life cycle", "product-service", "repairability",
        "durability", "material circularity", "sustainable material",
        "design for disassembly", "design for longevity",
        "design for sustainability", "product develop",
    ]

    direction_results = []
    for r in records:
        title = (r.get("title") or "").lower()
        abstract = (r.get("abstract") or "").lower()
        keywords = (r.get("keywords") or "").lower()
        journal = (r.get("journal") or "").lower()
        combined = f"{title} {abstract} {keywords} {journal}"

        is_industrial = any(kw in combined for kw in industrial_keywords)

        # Check each drift category
        drift_hits = []
        for cat_name, cat_config in drift_config.items():
            for kw in cat_config.get("keywords", []):
                if kw.lower() in combined:
                    drift_hits.append((cat_name, kw, cat_config.get("action", "flag_as_drift")))
                    break

        if drift_hits:
            actions = [h[2] for h in drift_hits]
            if "flag_as_drift" in actions and not is_industrial:
                direction = "DRIFT"
            elif is_industrial:
                direction = "MIXED"
            else:
                direction = "UNCLEAR"
        elif is_industrial:
            direction = "ON_TOPIC"
        else:
            direction = "UNCLEAR"

        r["_drift_direction"] = direction
        r["_drift_hits"] = [f"{h[0]}:{h[1]}" for h in drift_hits]
        direction_results.append(r)

    return direction_results


# ═══════════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════════

def main():
    preset = load_preset()
    preset_name = preset["preset_name"]
    preset_name_cn = preset["preset_name_cn"]

    # Extract config values
    source_alloc = preset["source_allocation"]
    crossref_limit = source_alloc["crossref"]
    openalex_limit = source_alloc["openalex"]
    ss_limit = source_alloc["semantic_scholar"]
    total_target = source_alloc["total_target"]

    trial_criteria = preset["trial_success_criteria"]
    year_start = trial_criteria.get("year_range", "2015-2026").split("-")[0]
    year_end = trial_criteria.get("year_range", "2015-2026").split("-")[1]
    min_pool = trial_criteria.get("min_final_candidate_pool", 50)
    min_ai_pool = trial_criteria.get("min_ai_reading_pool", 30)
    min_high_med = trial_criteria.get("min_high_plus_medium", 50)
    max_drift = trial_criteria.get("max_drift_rate", 0.20)

    START_YEAR = int(year_start)
    END_YEAR = int(year_end)

    print()
    print("=" * 70)
    print(f"  100-RECORD TRIAL — {preset_name}")
    print(f"  {preset_name_cn}")
    print(f"  v{preset.get('version', '0.4.8')}")
    print("=" * 70)
    print(f"  Source allocation: Crossref:{crossref_limit} | OpenAlex:{openalex_limit} | S2:{ss_limit}")
    print(f"  Year range: {START_YEAR}-{END_YEAR}")
    print(f"  Target total: {total_target} | Min final pool: {min_pool}")
    print("=" * 70)
    print()

    # ── Step 1: Create project ───────────────────────────────────
    print("Step 1/12: Creating project...")
    pm = ProjectManager()

    config = {
        "topic": preset_name,
        "language": "Bilingual",
        "review_type": "Scoping Review",
        "time_range": {"start": START_YEAR, "end": END_YEAR},
        "databases": ["OpenAlex", "Crossref", "Semantic Scholar"],
        "generate_cn_template": True,
        "generate_en_template": True,
        "full_text_strategy": "auto_downgrade",
        "download_oa": True,
        "enable_full_text_acquisition": True,
        "topic_preset": preset_name_cn,
        "preset_keywords": ", ".join(
            preset["keyword_groups"]["A_industrial_product_design"]["terms"]
            + preset["keyword_groups"]["B_sustainable_design"]["terms"]
            + preset["keyword_groups"]["C_circular_design"]["terms"]
        ),
        "preset_exclude_keywords": ", ".join(
            sum(
                [v for v in preset.get("exclusion_keywords", {}).values()], []
            )
        ),
        "max_results": total_target,
    }
    project_dir = pm.create_project(config)
    print(f"  Project: {project_dir.name}")
    print(f"  Path: {project_dir}")
    print()

    # ── Step 2: Build queries ────────────────────────────────────
    print("Step 2/12: Building queries from YAML keyword groups...")
    queries = build_queries(preset)
    for db, q in queries.items():
        print(f"  {db}: {q[:150]}...")
    print()

    # ── Step 3: Fetch metadata ───────────────────────────────────
    print("Step 3/12: Fetching REAL metadata from APIs...")
    fetcher = MetadataFetcher()
    all_records = []
    api_stats = {}
    openalex_pre_filter = 0

    # Crossref first (primary source)
    print(f"  Crossref (target: {crossref_limit})...")
    try:
        cr_records = fetcher.fetch_crossref(
            query=queries["Crossref"],
            max_results=crossref_limit,
            project_dir=project_dir,
            start_year=START_YEAR,
            end_year=END_YEAR,
        )
        for r in cr_records:
            r["data_mode"] = "REAL"
            r["retrieval_status"] = "OK"
        all_records.extend(cr_records)
        api_stats["Crossref"] = {"status": "OK", "count": len(cr_records)}
        print(f"    {len(cr_records)} records (OK)")
    except Exception as e:
        api_stats["Crossref"] = {"status": "FAILED", "count": 0, "error": str(e)}
        print(f"    FAILED — {e}")

    # OpenAlex (secondary)
    print(f"  OpenAlex (target: {openalex_limit})...")
    try:
        oa_records = fetcher.fetch_openalex(
            query=queries["OpenAlex"],
            max_results=openalex_limit,
            project_dir=project_dir,
            start_year=START_YEAR,
            end_year=END_YEAR,
        )
        openalex_pre_filter = len(oa_records)
        for r in oa_records:
            r["data_mode"] = "REAL"
            r["retrieval_status"] = "OK"
        # Apply post-fetch topic filter
        oa_passed, oa_excluded = openalex_topic_filter(oa_records)
        for r in oa_passed:
            all_records.append(r)
        api_stats["OpenAlex"] = {
            "status": "OK",
            "count": len(oa_records),
            "passed_topic_filter": len(oa_passed),
            "excluded_topic_filter": len(oa_excluded),
        }
        print(f"    {len(oa_records)} fetched → {len(oa_passed)} passed topic filter, {len(oa_excluded)} excluded")
        # Save excluded for audit
        if oa_excluded:
            import pandas as pd
            clean_dir = project_dir / "03_metadata_cleaned"
            ensure_dir(clean_dir)
            pd.DataFrame(oa_excluded).to_excel(
                clean_dir / "openalex_topic_filter_excluded.xlsx", index=False
            )
    except Exception as e:
        api_stats["OpenAlex"] = {"status": "FAILED", "count": 0, "error": str(e)}
        print(f"    FAILED — {e}")

    # Semantic Scholar (supplementary)
    print(f"  Semantic Scholar (target: {ss_limit})...")
    try:
        ss_records = fetcher.fetch_semantic_scholar(
            query=queries["Semantic_Scholar"],
            max_results=ss_limit,
            project_dir=project_dir,
            start_year=START_YEAR,
            end_year=END_YEAR,
        )
        for r in ss_records:
            r["data_mode"] = "REAL"
            r["retrieval_status"] = "OK"
        all_records.extend(ss_records)
        api_stats["Semantic Scholar"] = {"status": "OK", "count": len(ss_records)}
        print(f"    {len(ss_records)} records (OK)")
    except Exception as e:
        api_stats["Semantic Scholar"] = {"status": "FAILED", "count": 0, "error": str(e)}
        print(f"    FAILED (429 or other) — {e}")

    total_before_dedup = len(all_records)
    api_failed = sum(1 for v in api_stats.values() if v.get("status") == "FAILED")
    print(f"  Total before dedup: {total_before_dedup}")
    print()

    if not all_records:
        print("ERROR: Zero records returned. Aborting trial.")
        return project_dir

    # ── Step 4: Dedup ────────────────────────────────────────────
    print("Step 4/12: Deduplicating (conservative 5-level)...")
    dedup = Deduplicator()
    cleaned = dedup.clean_records(all_records)
    unique_records, duplicates, dup_report = dedup.deduplicate(cleaned)
    dedup.save_results(project_dir, unique_records, duplicates, prefix="trial100_")
    print(f"  Unique: {len(unique_records)} | Duplicates removed: {len(duplicates)}")
    print()

    # ── Step 5: Year filter ──────────────────────────────────────
    print("Step 5/12: Year range filter...")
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
    if out_of_range:
        import pandas as pd
        clean_dir = project_dir / "03_metadata_cleaned"
        ensure_dir(clean_dir)
        pd.DataFrame(out_of_range).to_excel(
            clean_dir / "out_of_range_records.xlsx", index=False
        )
    print()

    # ── Step 6: Strict exclusion filter ──────────────────────────
    print("Step 6/12: Strict exclusion keyword filter...")
    unique_records, excluded_strict = apply_strict_exclusions(unique_records, preset)
    print(f"  Kept: {len(unique_records)} | Strict-excluded: {len(excluded_strict)}")
    for ex in excluded_strict:
        reason = ex.get("_exclusion_filter", "unknown")
        title_short = (ex.get("title") or "")[:80]
        print(f"    EXCLUDED [{reason}]: {title_short}")
    print()

    # ── Step 7: Verify + Score + Classify ────────────────────────
    print("Step 7/12: Verify + Improved Relevance Score + Classify...")
    verifier = Verifier()
    unique_records = verifier.verify_all(unique_records)
    verifier.generate_report(project_dir)

    # Use v0.4.8 improved relevance scoring
    unique_records, improved_rel_stats = apply_improved_scoring(unique_records)

    # Also run the standard scorer to save results properly
    relevance_scorer = RelevanceScorer()
    relevance_scorer.save_results(unique_records, project_dir, prefix="trial100_")
    relevance_scorer.stats = improved_rel_stats

    classifier = Classifier()
    unique_records = classifier.classify_all(unique_records)
    classifier.generate_report(project_dir)
    classifier.build_classification_matrix(unique_records, project_dir, prefix="trial100_")

    print(f"  Improved Relevance: H={improved_rel_stats['high']} M={improved_rel_stats['medium']} L={improved_rel_stats['low']} X={improved_rel_stats['exclude']}")
    print(f"  Verified: {verifier.stats.get('verified_basic', 0)}")
    print()

    # ── Step 8: PRISMA + Candidate Pools ────────────────────────
    print("Step 8/12: PRISMA + Candidate Pools...")
    dedup_stats = {
        "total_input": total_before_dedup,
        "total_duplicates": len(duplicates),
        "unique_output": len(unique_records),
    }

    # Build search log for PRISMA
    search_log = []
    for db_name, stats in api_stats.items():
        if stats.get("status") == "OK":
            search_log.append({
                "database": db_name,
                "query": queries.get(db_name, "")[:200],
                "results": stats.get("count", 0),
                "date": datetime.now().strftime("%Y-%m-%d"),
            })

    prisma = PRISMABuilder()
    prisma.build_prisma(
        unique_records, project_dir,
        dedup_stats=dedup_stats,
        search_log=search_log,
        prefix="trial100_",
    )

    pool_builder = CandidatePoolBuilder()
    pool_builder.build_pools(unique_records, dedup_stats=dedup_stats)
    pools_dir = project_dir / "07_candidate_pools"
    pool_builder.save_pools(pools_dir, project_config=config)

    pool_stats = pool_builder.stats
    print(f"  Final candidate pool: {pool_stats.get('final_pool', 0)}")
    print(f"  AI reading pool: {pool_stats.get('ai_reading_total', 0)}")
    print(f"  Manual review: {pool_stats.get('manual_review', 0)}")
    print(f"  Excluded: {pool_stats.get('excluded', 0)}")
    print()

    # ── Step 9: Full Text Acquisition ────────────────────────────
    print("Step 9/12: Full-text acquisition (legal OA only)...")
    ft_stats = {}
    try:
        ft_manager = FullTextAcquisitionManager(project_dir)
        ft_results = ft_manager.run_full_acquisition(unique_records)
        ft_stats = ft_manager.stats if hasattr(ft_manager, 'stats') else {}
        print(f"  Full text URL available: {ft_stats.get('full_text_url_available', 0)}")
        print(f"  Abstract only: {ft_stats.get('abstract_only', 0)}")
        print(f"  Metadata only: {ft_stats.get('metadata_only', 0)}")
        print(f"  Inaccessible: {ft_stats.get('inaccessible_full_text', 0)}")
    except Exception as e:
        print(f"  FT acquisition: error — {e}")
    print()

    # ── Step 10: Data Quality Audit ──────────────────────────────
    print("Step 10/12: Data quality audit...")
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

    # ── Step 11: Direction drift analysis ────────────────────────
    print("Step 11/12: Direction drift analysis...")
    unique_records = analyze_drift(unique_records, preset)

    drift_count = sum(1 for r in unique_records if r.get("_drift_direction") == "DRIFT")
    on_topic_count = sum(1 for r in unique_records if r.get("_drift_direction") == "ON_TOPIC")
    mixed_count = sum(1 for r in unique_records if r.get("_drift_direction") == "MIXED")
    unclear_count = sum(1 for r in unique_records if r.get("_drift_direction") == "UNCLEAR")
    total_checked = len(unique_records)
    drift_rate = drift_count / max(total_checked, 1)

    # Per-source drift
    crossref_records = [r for r in unique_records if r.get("source_database") == "Crossref"]
    openalex_records = [r for r in unique_records if r.get("source_database") == "OpenAlex"]
    ss_records = [r for r in unique_records if r.get("source_database") == "Semantic Scholar"]

    crossref_drift = sum(1 for r in crossref_records if r.get("_drift_direction") == "DRIFT")
    openalex_drift = sum(1 for r in openalex_records if r.get("_drift_direction") == "DRIFT")
    crossref_precision = (
        sum(1 for r in crossref_records if r.get("_drift_direction") in ("ON_TOPIC", "MIXED"))
        / max(len(crossref_records), 1)
    )
    openalex_precision = (
        sum(1 for r in openalex_records if r.get("_drift_direction") in ("ON_TOPIC", "MIXED"))
        / max(len(openalex_records), 1)
    )

    print(f"  ON_TOPIC: {on_topic_count} | MIXED: {mixed_count} | DRIFT: {drift_count} | UNCLEAR: {unclear_count}")
    print(f"  Drift rate: {drift_rate:.1%} (threshold: ≤ {max_drift:.0%})")
    print(f"  Crossref precision: {crossref_precision:.1%} | OpenAlex precision: {openalex_precision:.1%}")
    print()

    # ── Step 12: Statistics aggregation ──────────────────────────
    print("Step 12/12: Generating comprehensive report...")

    # DOI stats
    doi_valid = sum(1 for r in unique_records if r.get("doi"))
    doi_missing = len(unique_records) - doi_valid

    # Year range
    years = [r.get("year") for r in unique_records if r.get("year") is not None]
    actual_year_min = min(years) if years else None
    actual_year_max = max(years) if years else None

    # Sample data
    sample_count = sum(1 for r in unique_records if r.get("data_mode") == "SAMPLE")

    # Per-source counts
    cr_count = api_stats.get("Crossref", {}).get("count", 0)
    oa_fetched = api_stats.get("OpenAlex", {}).get("count", 0)
    oa_passed = api_stats.get("OpenAlex", {}).get("passed_topic_filter", 0)
    oa_excluded_topic = api_stats.get("OpenAlex", {}).get("excluded_topic_filter", 0)
    ss_count = api_stats.get("Semantic Scholar", {}).get("count", 0)

    # High + medium from improved scorer
    high_plus_medium = improved_rel_stats.get("high", 0) + improved_rel_stats.get("medium", 0)

    # ── Decision logic ───────────────────────────────────────────
    final_pool = pool_stats.get("final_pool", len(unique_records))
    ai_pool = pool_stats.get("ai_reading_total", 0)

    if sample_count > 0:
        decision = "NOT_READY"
        decision_reason = f"Sample data detected (count={sample_count})"
    elif total_before_dedup == 0:
        decision = "NOT_READY"
        decision_reason = "Zero records returned from all sources"
    elif final_pool < min_pool:
        if final_pool >= 40:
            decision = "ADJUST_QUERY_FIRST"
            decision_reason = f"Final pool ({final_pool}) below {min_pool} minimum but above 40"
        else:
            decision = "NOT_READY"
            decision_reason = f"Final pool too small ({final_pool} < {min_pool})"
    elif drift_rate > max_drift:
        decision = "ADJUST_QUERY_FIRST"
        decision_reason = f"Drift rate {drift_rate:.1%} > {max_drift:.0%} threshold"
    elif high_plus_medium < min_high_med:
        decision = "ADJUST_QUERY_FIRST"
        decision_reason = f"H+M ({high_plus_medium}) < {min_high_med} minimum"
    elif ai_pool < min_ai_pool:
        decision = "ADJUST_QUERY_FIRST"
        decision_reason = f"AI reading pool ({ai_pool}) < {min_ai_pool} minimum"
    else:
        decision = "PROCEED_TO_AI_READING"
        decision_reason = (
            f"All criteria met: pool={final_pool}/{min_pool}, "
            f"H+M={high_plus_medium}/{min_high_med}, "
            f"drift={drift_rate:.1%}≤{max_drift:.0%}, "
            f"AI pool={ai_pool}/{min_ai_pool}"
        )

    print(f"  DECISION: {decision}")
    print(f"  Reason: {decision_reason}")
    print()

    # ══════════════════════════════════════════════════════════════
    # REPORT GENERATION
    # ══════════════════════════════════════════════════════════════
    report_dir = project_dir / "00_trial_reports"
    ensure_dir(report_dir)

    # ── Build per-source breakdown table ─────────────────────────
    source_breakdown_rows = []
    for r in unique_records:
        db = r.get("source_database", "unknown")
        source_breakdown_rows.append({
            "source": db,
            "title": r.get("title", "")[:100],
            "year": r.get("year"),
            "journal": r.get("journal", "")[:50],
            "doi": r.get("doi", ""),
            "relevance_level": r.get("Relevance_Level", "?"),
            "relevance_score": r.get("Relevance_Score", 0),
            "direction": r.get("_drift_direction", "?"),
            "screening_notes": r.get("Screening_Notes", ""),
            "acquisition_status": r.get("full_text_acquisition_status", "unknown"),
        })

    # ── Decision JSON ────────────────────────────────────────────
    decision_data = {
        "trial_topic": preset_name_cn,
        "trial_date": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
        "project_id": project_dir.name,
        "version": preset.get("version", "0.4.8"),
        "preset_file": str(PRESET_PATH),
        "sample_data_count": sample_count,
        "retrieval_summary": {
            "crossref_returned": cr_count,
            "openalex_fetched": oa_fetched,
            "openalex_passed_topic_filter": oa_passed,
            "openalex_excluded_topic_filter": oa_excluded_topic,
            "semantic_scholar_returned": ss_count,
            "api_failed_or_rate_limited": api_failed,
            "total_before_dedup": total_before_dedup,
            "duplicates_removed": len(duplicates),
            "strict_exclusions_applied": len(excluded_strict),
            "final_after_all_filters": len(unique_records),
        },
        "data_validity": {
            "doi_valid": doi_valid,
            "doi_missing": doi_missing,
            "requested_year_range": f"{START_YEAR}-{END_YEAR}",
            "actual_year_range": f"{actual_year_min}-{actual_year_max}",
            "out_of_range_records": len(out_of_range),
        },
        "candidate_pools": {
            "final_candidate_pool": final_pool,
            "ai_reading_pool": ai_pool,
            "manual_review_pool": pool_stats.get("manual_review", 0),
            "excluded_pool": pool_stats.get("excluded", 0) + len(excluded_strict),
            "relevance_high": improved_rel_stats.get("high", 0),
            "relevance_medium": improved_rel_stats.get("medium", 0),
            "relevance_low": improved_rel_stats.get("low", 0),
            "relevance_exclude": improved_rel_stats.get("exclude", 0),
            "high_plus_medium": high_plus_medium,
        },
        "full_text_acquisition": {
            "full_text_downloaded": ft_stats.get("full_text_downloaded", 0),
            "full_text_url_available": ft_stats.get("full_text_url_available", 0),
            "abstract_only": ft_stats.get("abstract_only", 0),
            "metadata_only": ft_stats.get("metadata_only", 0),
            "inaccessible_full_text": ft_stats.get("inaccessible_full_text", 0),
        },
        "direction_drift": {
            "on_topic_total": on_topic_count,
            "mixed_count": mixed_count,
            "drift_count": drift_count,
            "unclear_count": unclear_count,
            "drift_rate": round(drift_rate, 4),
            "crossref_precision": round(crossref_precision, 4),
            "openalex_precision": round(openalex_precision, 4),
        },
        "source_performance": {
            "crossref": {
                "returned": cr_count,
                "precision": round(crossref_precision, 4),
                "drift_count": crossref_drift,
            },
            "openalex": {
                "fetched": oa_fetched,
                "passed_topic_filter": oa_passed,
                "precision": round(openalex_precision, 4),
                "drift_count": openalex_drift,
            },
            "semantic_scholar": {
                "returned": ss_count,
                "note": "API key may be required for reliable access",
            },
        },
        "decision": decision,
        "decision_reason": decision_reason,
        "criteria_check": {
            "sample_data_zero": {"passed": sample_count == 0, "value": sample_count, "threshold": "= 0"},
            "year_range": {"passed": actual_year_min >= START_YEAR if actual_year_min else False, "value": f"{actual_year_min}-{actual_year_max}", "threshold": f"{START_YEAR}-{END_YEAR}"},
            "final_pool_min": {"passed": final_pool >= min_pool, "value": final_pool, "threshold": f"≥ {min_pool}"},
            "high_plus_medium_min": {"passed": high_plus_medium >= min_high_med, "value": high_plus_medium, "threshold": f"≥ {min_high_med}"},
            "ai_reading_pool_min": {"passed": ai_pool >= min_ai_pool, "value": ai_pool, "threshold": f"≥ {min_ai_pool}"},
            "max_drift_rate": {"passed": drift_rate <= max_drift, "value": round(drift_rate, 4), "threshold": f"≤ {max_drift}"},
        },
    }

    decision_path = report_dir / f"sustainable_industrial_design_100_record_trial_decision.json"
    with open(decision_path, "w", encoding="utf-8") as f:
        json.dump(decision_data, f, ensure_ascii=False, indent=2)
    print(f"  Saved: {decision_path}")

    # ── Excel table ──────────────────────────────────────────────
    try:
        import pandas as pd
        df = pd.DataFrame(source_breakdown_rows)
        table_path = report_dir / f"sustainable_industrial_design_100_record_trial_table.xlsx"
        df.to_excel(table_path, index=False)
        print(f"  Saved: {table_path}")
    except Exception as e:
        print(f"  XLSX save failed: {e}")

    # ── Comprehensive Markdown report ────────────────────────────
    # Build per-source breakdown sections
    crossref_rows = []
    openalex_rows = []
    ss_rows_output = []
    for i, r in enumerate(source_breakdown_rows):
        row = (
            f"| {i+1} | {r['title'][:80]} | {r['year']} | {r['journal'][:40]} | "
            f"{r['doi'][:30]} | {r['relevance_level']} | {r['direction']} | "
            f"{r['acquisition_status']} |"
        )
        if r["source"] == "Crossref":
            crossref_rows.append(row)
        elif r["source"] == "OpenAlex":
            openalex_rows.append(row)
        elif r["source"] == "Semantic Scholar":
            ss_rows_output.append(row)

    # Relevance distribution
    def pct(count, total):
        return f"{count/total*100:.1f}%" if total > 0 else "0%"

    report = f"""# Sustainable Industrial Design — 100 Record Trial Report

**Date**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
**Project**: `{project_dir.name}`
**Version**: v{preset.get('version', '0.4.8')}
**Topic**: {preset_name_cn}
**Review Type**: Scoping Review | **Language**: Bilingual (CN/EN)

---

## 1. Executive Summary

| Metric | Value | Threshold | Status |
|--------|-------|-----------|--------|
| Decision | **{decision}** | — | — |
| Final candidate pool | {final_pool} | ≥ {min_pool} | {'✓' if final_pool >= min_pool else '✗'} |
| H+M relevance | {high_plus_medium} | ≥ {min_high_med} | {'✓' if high_plus_medium >= min_high_med else '✗'} |
| AI reading pool | {ai_pool} | ≥ {min_ai_pool} | {'✓' if ai_pool >= min_ai_pool else '✗'} |
| Drift rate | {drift_rate:.1%} | ≤ {max_drift:.0%} | {'✓' if drift_rate <= max_drift else '✗'} |
| Sample data | {sample_count} | = 0 | {'✓' if sample_count == 0 else '✗'} |
| Crossref precision | {crossref_precision:.1%} | ≥ 80% | {'✓' if crossref_precision >= 0.80 else '✗'} |
| OpenAlex precision | {openalex_precision:.1%} | ≥ 30% | {'✓' if openalex_precision >= 0.30 else '✗'} |

---

## 2. Retrieval Summary

| Metric | Value |
|--------|-------|
| Crossref returned | **{cr_count}** |
| OpenAlex fetched | **{oa_fetched}** (passed topic filter: {oa_passed}, excluded: {oa_excluded_topic}) |
| Semantic Scholar returned | **{ss_count}** |
| API failed / rate limited | {api_failed} |
| Total before dedup | **{total_before_dedup}** |
| Duplicates removed | {len(duplicates)} |
| Strict exclusion filtered | {len(excluded_strict)} |
| Final after all filters | **{len(unique_records)}** |
| Sample data count | **{sample_count}** (all real) |

### Query Strategy

**Group A** (Industrial/Product Design — AND-mandatory):
```
{', '.join(preset['keyword_groups']['A_industrial_product_design']['terms'])}
```

**Group B** (Sustainable Design):
```
{', '.join(preset['keyword_groups']['B_sustainable_design']['terms'])}
```

**Group C** (Circular Design):
```
{', '.join(preset['keyword_groups']['C_circular_design']['terms'])}
```

**Logic**: (Group A) AND (Group B OR Group C)

**OpenAlex query**: `{queries['OpenAlex'][:200]}...`
**Crossref query**: `{queries['Crossref'][:200]}...`
**S2 query**: `{queries['Semantic_Scholar'][:200]}...`

---

## 3. Data Validity

| Metric | Value |
|--------|-------|
| DOI valid | {doi_valid} ({pct(doi_valid, len(unique_records))}) |
| DOI missing | {doi_missing} |
| Requested year range | {START_YEAR}–{END_YEAR} |
| Actual year range | {actual_year_min}–{actual_year_max} |
| Out of range records | {len(out_of_range)} |
| Verified records | {verifier.stats.get('verified_basic', 0)} |

---

## 4. Candidate Pools

| Metric | Value |
|--------|-------|
| **Final candidate pool** | **{final_pool}** |
| **AI reading pool** | **{ai_pool}** |
| Manual review pool | {pool_stats.get('manual_review', 0)} |
| Excluded pool | {pool_stats.get('excluded', 0) + len(excluded_strict)} |
| Relevance: High | {improved_rel_stats.get('high', 0)} ({pct(improved_rel_stats.get('high', 0), len(unique_records))}) |
| Relevance: Medium | {improved_rel_stats.get('medium', 0)} ({pct(improved_rel_stats.get('medium', 0), len(unique_records))}) |
| Relevance: Low | {improved_rel_stats.get('low', 0)} ({pct(improved_rel_stats.get('low', 0), len(unique_records))}) |
| Relevance: Exclude | {improved_rel_stats.get('exclude', 0)} ({pct(improved_rel_stats.get('exclude', 0), len(unique_records))}) |
| **High + Medium** | **{high_plus_medium}** ({pct(high_plus_medium, len(unique_records))}) |

---

## 5. Full-Text Acquisition (Legal OA Only)

| Metric | Value |
|--------|-------|
| Full text downloaded | {ft_stats.get('full_text_downloaded', 0)} |
| Full text URL available (OA link found) | **{ft_stats.get('full_text_url_available', 0)}** |
| Abstract only | {ft_stats.get('abstract_only', 0)} |
| Metadata only | {ft_stats.get('metadata_only', 0)} |
| Inaccessible full text | {ft_stats.get('inaccessible_full_text', 0)} |

---

## 6. Direction Drift Check

| Category | Count | Percentage |
|----------|-------|------------|
| **ON_TOPIC** (industrial/product/eco/circular design) | **{on_topic_count}** | {pct(on_topic_count, total_checked)} |
| MIXED (industrial + drift keywords) | {mixed_count} | {pct(mixed_count, total_checked)} |
| DRIFT (off-topic adjacent fields) | {drift_count} | {pct(drift_count, total_checked)} |
| UNCLEAR | {unclear_count} | {pct(unclear_count, total_checked)} |
| **Drift rate** | **{drift_rate:.1%}** | Threshold: ≤ {max_drift:.0%} |

### Drift Categories Applied
{chr(10).join(f"- **{cat_name}** ({cat_config.get('action', 'flag_as_drift')}): {', '.join(cat_config.get('keywords', [])[:8])}..." for cat_name, cat_config in preset.get('drift_detection', {}).get('categories', {}).items())}

### Strict Exclusion Keywords Applied
{chr(10).join(f"- **{cat_name}**: {', '.join(terms[:6])}..." for cat_name, terms in preset.get('exclusion_keywords', {}).items())}

---

## 7. Source-by-Source Quality Assessment

| Source | Total | ON_TOPIC | DRIFT | UNCLEAR | Precision | Recommendation |
|--------|-------|----------|-------|---------|-----------|----------------|
| **Crossref** | {len(crossref_records)} | {sum(1 for r in crossref_records if r.get('_drift_direction') == 'ON_TOPIC')} | {crossref_drift} | {sum(1 for r in crossref_records if r.get('_drift_direction') == 'UNCLEAR')} | **{crossref_precision:.1%}** | {'Primary source' if crossref_precision >= 0.80 else 'Review query'} |
| **OpenAlex** | {len(openalex_records)} | {sum(1 for r in openalex_records if r.get('_drift_direction') == 'ON_TOPIC')} | {openalex_drift} | {sum(1 for r in openalex_records if r.get('_drift_direction') == 'UNCLEAR')} | **{openalex_precision:.1%}** | {'Secondary source' if openalex_precision >= 0.30 else 'Needs further tuning'} |
| **Semantic Scholar** | {len(ss_records)} | {sum(1 for r in ss_records if r.get('_drift_direction') == 'ON_TOPIC')} | {sum(1 for r in ss_records if r.get('_drift_direction') == 'DRIFT')} | {sum(1 for r in ss_records if r.get('_drift_direction') == 'UNCLEAR')} | {'—' if len(ss_records) == 0 else f'{sum(1 for r in ss_records if r.get("_drift_direction") in ("ON_TOPIC", "MIXED")) / max(len(ss_records), 1):.1%}'} | {'Supplementary' if len(ss_records) > 0 else 'API key needed'} |

---

## 8. Crossref Results (Primary Source)

| # | Title | Year | Journal | DOI | Relevance | Direction | FT |
|---|-------|------|---------|-----|-----------|-----------|----|
{chr(10).join(crossref_rows) if crossref_rows else '| — | No Crossref results | — | — | — | — | — | — |'}

---

## 9. OpenAlex Results (Post Topic-Filter)

| # | Title | Year | Journal | DOI | Relevance | Direction | FT |
|---|-------|------|---------|-----|-----------|-----------|----|
{chr(10).join(openalex_rows) if openalex_rows else '| — | No OpenAlex results after topic filter | — | — | — | — | — | — |'}

**Note**: {oa_excluded_topic} OpenAlex records were excluded by the post-fetch topic filter (no design anchor terms in title/abstract, or medical/chemistry journal).

---

## 10. Semantic Scholar Results

| # | Title | Year | Journal | DOI | Relevance | Direction | FT |
|---|-------|------|---------|-----|-----------|-----------|----|
{chr(10).join(ss_rows_output) if ss_rows_output else '| — | No Semantic Scholar results (API rate-limited or empty) | — | — | — | — | — | — |'}

---

## 11. Decision

**{decision}**

**Reason**: {decision_reason}

### Criteria Check Detail

| Criterion | Value | Threshold | Pass |
|-----------|-------|-----------|------|
| Sample data = 0 | {sample_count} | = 0 | {'✓' if sample_count == 0 else '✗'} |
| Year range | {actual_year_min}–{actual_year_max} | {START_YEAR}–{END_YEAR} | {'✓' if actual_year_min and actual_year_min >= START_YEAR else '✗'} |
| Final pool ≥ {min_pool} | {final_pool} | ≥ {min_pool} | {'✓' if final_pool >= min_pool else '✗'} |
| H+M ≥ {min_high_med} | {high_plus_medium} | ≥ {min_high_med} | {'✓' if high_plus_medium >= min_high_med else '✗'} |
| AI reading pool ≥ {min_ai_pool} | {ai_pool} | ≥ {min_ai_pool} | {'✓' if ai_pool >= min_ai_pool else '✗'} |
| Drift rate ≤ {max_drift:.0%} | {drift_rate:.1%} | ≤ {max_drift:.0%} | {'✓' if drift_rate <= max_drift else '✗'} |
| Crossref precision ≥ 80% | {crossref_precision:.1%} | ≥ 80% | {'✓' if crossref_precision >= 0.80 else '✗'} |
| OpenAlex precision ≥ 30% | {openalex_precision:.1%} | ≥ 30% | {'✓' if openalex_precision >= 0.30 else '✗'} |

### Next Actions

"""
    if decision == "PROCEED_TO_AI_READING":
        report += f"""1. The trial is successful. Proceed to AI reading phase.
2. Use the AI reading pool ({ai_pool} papers) for systematic review.
3. The {pool_stats.get('manual_review', 0)} papers in manual review can be spot-checked.
4. Full-text acquisition report available in the project directory.
"""
    elif decision == "ADJUST_QUERY_FIRST":
        report += f"""1. Adjust query strategy to address the issues identified above.
2. Consider: further narrowing of keyword groups, additional exclusion terms, or different source weighting.
3. Re-run 100-record trial after adjustments.
"""
    else:
        report += """1. Review the retrieval strategy fundamentally.
2. Check API availability and network connectivity.
3. Consider manual keyword curation or a broader topic scope.
"""

    report += f"""
---

*Generated by Design Review Workflow v{preset.get('version', '0.4.8')} — 100-Record Trial Runner*
*Real API calls to OpenAlex, Crossref, and Semantic Scholar on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
*Preset: {PRESET_PATH}*
"""

    report_path = report_dir / f"sustainable_industrial_design_100_record_trial_report.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"  Saved: {report_path}")

    # ══════════════════════════════════════════════════════════════
    # FINAL SUMMARY
    # ══════════════════════════════════════════════════════════════
    print()
    print("=" * 70)
    print("  100-RECORD TRIAL COMPLETE")
    print("=" * 70)
    print(f"  Decision: {decision}")
    print(f"  Final pool: {final_pool}/{min_pool} | H+M: {high_plus_medium}/{min_high_med}")
    print(f"  Drift rate: {drift_rate:.1%} (max {max_drift:.0%})")
    print(f"  AI reading pool: {ai_pool}/{min_ai_pool}")
    print(f"  Crossref precision: {crossref_precision:.1%} | OpenAlex: {openalex_precision:.1%}")
    print(f"  API failures: {api_failed}")
    print(f"  Project: {project_dir}")
    print(f"  Reports: {report_dir}")
    print("=" * 70)

    return project_dir


if __name__ == "__main__":
    main()
