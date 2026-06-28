#!/usr/bin/env python3
"""
120-Record Trial Runner v0.4.9 — Crossref-Dominant Sustainable Industrial Design.

Key improvements over v0.4.8:
- Crossref-dominant source allocation (85/15/20)
- Improved high-relevance scoring with journal weighting
- Borderline candidate pool for papers with weak but present signals
- Stronger OpenAlex post-fetch filter (5 rules)
- Business/management CE drift category
- Updated decision criteria (drift ≤15%, pool ≥50)

Usage:
    python scripts/run_120_record_trial.py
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
from src.utils import setup_logging, ensure_dir

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

PRESET_PATH = (
    Path(__file__).resolve().parent.parent
    / "config" / "presets" / "sustainable_industrial_design.yaml"
)

logger = setup_logging("INFO")


def load_preset() -> Dict[str, Any]:
    with open(PRESET_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


# ---------------------------------------------------------------------------
# Journal weighting table (v0.4.9)
# ---------------------------------------------------------------------------

HIGH_WEIGHT_JOURNALS = [
    "design studies", "the design journal", "international journal of design",
    "journal of engineering design", "design and culture", "codesign", "co-design",
    "international journal of technology and design education",
    "journal of cleaner production", "sustainability",
    "resources conservation and recycling", "sustainable production and consumption",
    "research in engineering design", "archives of design research",
    "design issues", "design science", "design principles", "design management",
    "she ji", "proceedings of the design society", "journal of design research",
    "design research society", "international design journal",
    "journal of design sciences and applied arts",
    "strategic design research journal", "journal of design studio",
    "journal of integrated design research", "design science",
    "journal of mechanical design", "journal of engineering design",
    "journal of cultural product", "journal of industrial product design research",
]

# JCPro/Sustainability-family journals that need extra context
CONTEXT_REQUIRED_JOURNALS = [
    "journal of cleaner production", "sustainability",
    "resources conservation and recycling", "sustainable production and consumption",
]


# ---------------------------------------------------------------------------
# Query builder
# ---------------------------------------------------------------------------

def build_queries(preset: Dict[str, Any]) -> Dict[str, str]:
    """Build source-specific queries from YAML keyword groups."""
    groups = preset["keyword_groups"]
    a_terms = groups["A_industrial_product_design"]["terms"]
    b_terms = groups["B_sustainable_design"]["terms"]
    c_terms = groups["C_circular_design"]["terms"]

    # OpenAlex: short AND-structured (under 400 chars)
    oa_a = ["industrial design", "product design", "eco-design", "ecodesign",
            "design for sustainability", "design engineering"]
    oa_bc = ["sustainable design", "life cycle assessment", "circular economy",
             "product-service system", "design for disassembly", "circular design",
             "design for environment", "life cycle design"]
    a_part = " OR ".join(f'"{t}"' for t in oa_a)
    bc_part = " OR ".join(f'"{t}"' for t in oa_bc)
    openalex_query = f"({a_part}) AND ({bc_part})"

    # Crossref: OR-based, relevance-sorted
    all_terms = a_terms + b_terms + c_terms
    seen = set()
    unique_terms = []
    for t in all_terms:
        tl = t.lower()
        if tl not in seen:
            seen.add(tl)
            unique_terms.append(t)
    crossref_query = " OR ".join(f'"{t}"' for t in unique_terms)

    # Semantic Scholar: focused phrases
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
# Stronger OpenAlex post-fetch topic filter (v0.4.9)
# ---------------------------------------------------------------------------

DESIGN_TITLE_TERMS = [
    "design", "product design", "industrial design", "eco-design",
    "circular product design", "design for sustainability",
    "lifecycle design", "life cycle design", "sustainable product design",
    "design for disassembly", "design for longevity", "design for repair",
    "product-service system", "design engineering", "design process",
    "design research", "product redesign", "product development",
    "product family design", "product architecture",
]

DESIGN_ABSTRACT_TERMS = [
    "product design", "industrial design", "design engineering",
    "design process", "design research", "product develop", "product redesign",
    "design for sustainability", "design for disassembly",
    "product-service system",
]

SUSTAINABILITY_ABSTRACT_TERMS = [
    "sustainable", "sustainability", "circular", "eco-design", "ecodesign",
    "lifecycle", "life cycle", "life cycle assessment", "LCA",
    "product-service", "repair", "durability", "disassembly",
    "remanufacturing", "material circularity",
]

OPENALEX_DESIGN_JOURNALS = [
    "design studies", "design journal", "journal of engineering design",
    "research in engineering design", "proceedings of the design society",
    "archives of design research", "journal of mechanical design",
    "international journal of design", "design science",
    "journal of design research", "co-design", "design issues",
    "journal of cleaner production", "sustainability",
    "international design journal",
]


def openalex_strict_filter(records: List[Dict]) -> Tuple[List[Dict], List[Dict], List[Dict]]:
    """Stronger OpenAlex post-fetch filter (v0.4.9).

    Passes a record if ANY of:
    1. Title contains a design term
    2. Abstract contains both design AND sustainability terms
    3. Journal is a design/engineering design source
    4. Explicitly about DfS, PSS, DfD, repairability, durability

    Returns: (passed, manual_review, excluded)
    """
    passed = []
    manual_review = []
    excluded = []

    for r in records:
        title = (r.get("title") or "").lower()
        abstract = (r.get("abstract") or "").lower()
        journal = (r.get("journal") or "").lower()
        combined = f"{title} {abstract}"

        # Rule 1: title design term
        has_design_title = any(t in title for t in DESIGN_TITLE_TERMS)

        # Rule 2: abstract combo
        has_design_abstract = any(t in combined for t in DESIGN_ABSTRACT_TERMS)
        has_sustainability_abstract = any(t in combined for t in SUSTAINABILITY_ABSTRACT_TERMS)

        # Rule 3: design journal
        is_design_journal = any(dj in journal for dj in OPENALEX_DESIGN_JOURNALS)

        # Rule 4: explicit DfS/PSS/DfD
        explicit_terms = [
            "design for sustainability", "product-service system",
            "design for disassembly", "repairability", "durability",
            "design for longevity", "design for remanufacturing",
            "design for repair", "design for environment",
        ]
        has_explicit = any(et in combined for et in explicit_terms)

        # Medical/chemistry journal auto-exclude
        medical_chemistry_journals = [
            "lancet", "european heart", "new england journal",
            "jama", "bmj", "circulation", "blood", "neurology",
            "pediatrics", "obstetrics", "clinical nutrition",
            "public health nutrition", "oxidative medicine",
            "energy & environmental science", "advanced materials",
            "nature reviews materials", "materials today",
            "angewandte chemie", "journal of mammalogy",
        ]
        is_medical_chem = any(mj in journal for mj in medical_chemistry_journals)

        if is_medical_chem:
            r["_oa_filter_result"] = "excluded_medical_chemistry_journal"
            excluded.append(r)
        elif has_design_title:
            r["_oa_filter_result"] = "passed_title_design"
            passed.append(r)
        elif has_design_abstract and has_sustainability_abstract:
            r["_oa_filter_result"] = "passed_abstract_combo"
            passed.append(r)
        elif is_design_journal and has_sustainability_abstract:
            r["_oa_filter_result"] = "passed_design_journal"
            passed.append(r)
        elif has_explicit:
            r["_oa_filter_result"] = "passed_explicit_term"
            passed.append(r)
        elif has_design_abstract or is_design_journal:
            r["_oa_filter_result"] = "manual_review_partial_match"
            r["_needs_manual_review"] = True
            manual_review.append(r)
        else:
            r["_oa_filter_result"] = "excluded_no_match"
            excluded.append(r)

    return passed, manual_review, excluded


# ---------------------------------------------------------------------------
# Exclusion keyword strict filter (title-only)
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


def apply_strict_exclusions(
    records: List[Dict], preset: Dict[str, Any]
) -> Tuple[List[Dict], List[Dict]]:
    """Exclusion keywords checked against TITLE ONLY."""
    exclusion_config = preset.get("exclusion_keywords", {})
    all_exclusions = {}
    for category, terms in exclusion_config.items():
        for t in terms:
            all_exclusions[t.lower()] = category

    kept = []
    excluded = []
    for r in records:
        title = (r.get("title") or "").lower()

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

        has_design_in_title = any(t in title for t in DESIGN_ANCHOR_TERMS)
        if has_design_in_title:
            r["_exclusion_override"] = f"design_in_title_overrides_{hit_term}"
            kept.append(r)
        else:
            r["_exclusion_filter"] = f"{hit_category}:{hit_term}"
            excluded.append(r)

    return kept, excluded


# ---------------------------------------------------------------------------
# Improved relevance scoring (v0.4.9 — with journal weighting)
# ---------------------------------------------------------------------------

def improved_relevance_score_v049(record: Dict) -> Tuple[int, str, str]:
    """v0.4.9 relevance scoring with journal weighting and context requirements."""
    title = (record.get("title") or "").lower()
    abstract = (record.get("abstract") or "").lower()
    journal = (record.get("journal") or "").lower()
    combined = f"{title} {abstract}"

    score = 0
    reasons = []

    # ── Rule 1: Title contains core sustainable/circular design phrase ──
    core_phrases = [
        "circular product design", "sustainable product design",
        "design for sustainability", "eco-design", "ecodesign",
        "life cycle design", "lifecycle design",
        "design for disassembly", "design for repair",
        "design for longevity", "product-service system",
    ]
    if any(p in title for p in core_phrases):
        score += 6
        reasons.append("title_core_phrase")
    else:
        # ── Rule 2: Title/abstract design+sustainability combo ──
        design_terms = [
            "product design", "industrial design", "design engineering",
            "design process", "design research", "design methodology",
            "product development", "product redesign",
        ]
        sustainability_terms = [
            "sustainable", "sustainability", "circular", "eco-design",
            "ecodesign", "lifecycle", "life cycle", "product-service",
            "life cycle assessment", "LCA",
        ]
        has_design_combo = any(t in combined for t in design_terms)
        has_sustainability_combo = any(t in combined for t in sustainability_terms)
        if has_design_combo and has_sustainability_combo:
            score += 4
            reasons.append("combo_design_sustainability")

    # ── Rule 3: Journal weighting ──
    is_high_weight_journal = any(hwj in journal for hwj in HIGH_WEIGHT_JOURNALS)
    is_context_required = any(crj in journal for crj in CONTEXT_REQUIRED_JOURNALS)
    has_design_context = any(t in combined for t in [
        "product design", "industrial design", "design engineering",
        "design process", "eco-design", "circular product design",
        "design for sustainability", "product-service system",
    ])
    has_sustainability_context = any(t in combined for t in [
        "sustainable", "sustainability", "circular", "lifecycle",
        "life cycle", "eco-design", "ecodesign",
    ])

    if is_high_weight_journal:
        if is_context_required:
            # JCPro / Sustainability: must have design + sustainability context
            if has_design_context and has_sustainability_context:
                score += 3
                reasons.append(f"journal_weighted_context_OK:{journal[:30]}")
            elif has_design_context:
                score += 1
                reasons.append(f"journal_weak_context:{journal[:30]}")
        else:
            # Design journals: high weight if sustainability present
            if has_sustainability_context:
                score += 3
                reasons.append(f"design_journal_sustainability:{journal[:30]}")
            else:
                score += 1
                reasons.append(f"design_journal_general:{journal[:30]}")

    # ── Medium-relevance fallback ──
    if score == 0:
        if has_design_combo:
            score += 2
            reasons.append("design_term_found")
        if has_sustainability_combo:
            score += 1
            reasons.append("sustainability_term_found")

    # PSS / durability / repair signals
    pss_terms = [
        "product-service", "repairability", "durability",
        "design for disassembly", "design for longevity",
        "design for remanufacturing", "design for repair",
    ]
    if any(t in combined for t in pss_terms):
        score += 1
        reasons.append("pss_durability_signal")

    # ── Penalties ──
    # Architecture/urban (no design context)
    arch_terms = ["architecture", "urban planning", "urban design",
                   "building design", "landscape architecture"]
    if any(t in combined for t in arch_terms) and not has_design_combo:
        score -= 3
        reasons.append("penalty_architecture")

    # Medical/clinical
    medical_terms = ["clinical", "patient", "disease", "therapy", "surgery",
                      "diagnosis", "dementia", "pharmaceutical"]
    if any(t in combined for t in medical_terms):
        score -= 4
        reasons.append("penalty_medical")

    # Pure materials/chemistry
    chemistry_terms = ["lithium-ion", "battery electrode", "electrocatalysis",
                        "photocatalysis", "ammonia synthesis"]
    if any(t in combined for t in chemistry_terms):
        score -= 4
        reasons.append("penalty_chemistry")

    # ── Level ──
    if score >= 5:
        level = "high"
    elif score >= 2:
        level = "medium"
    elif score >= 0:
        level = "low"
    else:
        level = "exclude"

    return score, level, "; ".join(reasons) if reasons else "no_match"


def apply_improved_scoring(records: List[Dict]) -> Tuple[List[Dict], Dict]:
    """Apply v0.4.9 improved relevance scoring."""
    stats = {"high": 0, "medium": 0, "low": 0, "exclude": 0}
    for r in records:
        score, level, notes = improved_relevance_score_v049(r)
        r["Relevance_Score"] = score
        r["Relevance_Level"] = level
        r["Screening_Notes"] = notes
        stats[level] = stats.get(level, 0) + 1
    return records, stats


# ---------------------------------------------------------------------------
# Borderline candidate pool builder (v0.4.9 NEW)
# ---------------------------------------------------------------------------

def build_borderline_pool(records: List[Dict]) -> List[Dict]:
    """Build borderline candidate pool.

    Includes papers that:
    1. Have design context but weak sustainability signal (medium/low with design)
    2. Have sustainability/circular context but weak design signal
    3. Are UNCLEAR but not architecture/medical/nutrition/environmental
    4. Are uncertain discipline (not obviously off-topic)
    """
    borderline = []

    design_terms = [
        "product design", "industrial design", "design engineering",
        "design process", "design research", "product develop",
        "product redesign",
    ]
    sustainability_terms = [
        "sustainable", "sustainability", "circular", "lifecycle",
        "life cycle", "eco-design", "ecodesign", "product-service",
    ]
    off_topic_terms = [
        "architecture", "urban", "building", "clinical", "patient",
        "medical", "disease", "nutrition", "food", "agriculture",
        "lithium-ion", "battery", "electrode",
    ]

    for r in records:
        title = (r.get("title") or "").lower()
        abstract = (r.get("abstract") or "").lower()
        combined = f"{title} {abstract}"
        direction = r.get("_drift_direction", "")
        level = r.get("Relevance_Level", "")

        has_design = any(t in combined for t in design_terms)
        has_sustainability = any(t in combined for t in sustainability_terms)
        is_off_topic = any(t in combined for t in off_topic_terms)

        reason = None
        potential_section = None

        # Criterion 1: design present but sustainability weak
        if has_design and not has_sustainability and level in ("medium", "low"):
            reason = "Design context present but sustainability signal weak"
            potential_section = "Background / Design methodology"

        # Criterion 2: sustainability present but design weak
        elif has_sustainability and not has_design and level in ("medium", "low"):
            reason = "Sustainability/circular context present but design signal weak"
            potential_section = "Sustainability context / CE background"

        # Criterion 3: UNCLEAR but not clearly off-topic
        elif direction == "UNCLEAR" and not is_off_topic and level in ("medium", "low"):
            reason = "Unclear direction but no off-topic keywords detected"
            potential_section = "Manual review — may fit with closer reading"

        # Criterion 4: MIXED but low relevance
        elif direction == "MIXED" and level == "low":
            reason = "Mixed signals — both design and drift keywords present"
            potential_section = "Manual review — check context"

        if reason:
            borderline.append({
                "ID": r.get("id", ""),
                "Title": r.get("title", ""),
                "Year": r.get("year", ""),
                "Journal / Venue": r.get("journal", ""),
                "DOI": r.get("doi", ""),
                "Source Database": r.get("source_database", ""),
                "Reason for Borderline": reason,
                "Potential Inclusion Section": potential_section,
                "Needs Manual Check": "Yes",
                "Relevance_Level": level,
                "Direction": direction,
            })

    return borderline


# ---------------------------------------------------------------------------
# Direction drift analysis (v0.4.9 — expanded categories)
# ---------------------------------------------------------------------------

def analyze_drift(records: List[Dict], preset: Dict[str, Any]) -> List[Dict]:
    """Analyze direction drift with v0.4.9 expanded categories."""
    drift_config = preset.get("drift_detection", {}).get("categories", {})

    industrial_keywords = [
        "industrial design", "product design", "eco-design", "ecodesign",
        "sustainable design", "circular design", "circular product",
        "lifecycle", "life cycle", "product-service", "repairability",
        "durability", "material circularity", "sustainable material",
        "design for disassembly", "design for longevity",
        "design for sustainability", "product develop",
    ]

    # Category-specific drift counters
    drift_by_category = {
        "architecture_urban": 0,
        "medical_nutrition": 0,
        "business_management_ce": 0,
        "pure_materials_engineering": 0,
    }

    for r in records:
        title = (r.get("title") or "").lower()
        abstract = (r.get("abstract") or "").lower()
        keywords = (r.get("keywords") or "").lower()
        journal = (r.get("journal") or "").lower()
        combined = f"{title} {abstract} {keywords} {journal}"

        is_industrial = any(kw in combined for kw in industrial_keywords)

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

        # Only count as drift if the record is actually classified as DRIFT
        # (not ON_TOPIC or MIXED papers that happen to contain a drift keyword)
        if direction == "DRIFT":
            for h in drift_hits:
                cat = h[0]
                if cat == "architecture_urban":
                    drift_by_category["architecture_urban"] += 1
                elif cat == "medical_clinical":
                    drift_by_category["medical_nutrition"] += 1
                elif cat == "business_management_ce":
                    drift_by_category["business_management_ce"] += 1
                elif cat in ("pure_materials_energy", "agriculture_water"):
                    drift_by_category["pure_materials_engineering"] += 1

    return records, drift_by_category


# ═══════════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════════

def main():
    preset = load_preset()
    preset_name = preset["preset_name"]
    preset_name_cn = preset["preset_name_cn"]

    source_alloc = preset["source_allocation"]
    crossref_limit = source_alloc["crossref"]
    openalex_limit = source_alloc["openalex"]
    ss_limit = source_alloc["semantic_scholar"]

    trial_criteria = preset["trial_success_criteria"]
    START_YEAR = 2015
    END_YEAR = 2026
    min_pool = trial_criteria.get("min_final_candidate_pool", 50)
    min_ai_pool = trial_criteria.get("min_ai_reading_pool", 45)
    min_borderline = trial_criteria.get("min_borderline_pool_if_ai_below_50", 10)
    min_high_med = trial_criteria.get("min_high_plus_medium", 50)
    max_drift = trial_criteria.get("max_drift_rate", 0.15)

    print()
    print("=" * 70)
    print(f"  120-RECORD TRIAL v0.4.9 — {preset_name}")
    print(f"  {preset_name_cn}")
    print(f"  Crossref-Dominant Allocation")
    print("=" * 70)
    print(f"  Crossref: {crossref_limit} | OpenAlex: {openalex_limit} | S2: {ss_limit} (optional)")
    print(f"  Years: {START_YEAR}-{END_YEAR} | Target: 120")
    print(f"  Min pool: {min_pool} | Min H+M: {min_high_med} | Max drift: {max_drift:.0%}")
    print("=" * 70)
    print()

    # ── Step 1: Create project ───────────────────────────────────
    print("Step 1/12: Creating project...")
    pm = ProjectManager()

    all_exclusion_terms = []
    for terms in preset.get("exclusion_keywords", {}).values():
        all_exclusion_terms.extend(terms)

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
        "preset_exclude_keywords": ", ".join(all_exclusion_terms),
        "max_results": 120,
    }
    project_dir = pm.create_project(config)
    print(f"  Project: {project_dir.name}")
    print()

    # ── Step 2: Build queries ────────────────────────────────────
    print("Step 2/12: Building queries...")
    queries = build_queries(preset)
    for db, q in queries.items():
        print(f"  {db}: {q[:130]}...")
    print()

    # ── Step 3: Fetch metadata ───────────────────────────────────
    print("Step 3/12: Fetching REAL metadata...")
    fetcher = MetadataFetcher()
    all_records = []
    api_stats = {}

    # Crossref (primary — 85)
    print(f"  Crossref (target: {crossref_limit})...")
    try:
        cr_records = fetcher.fetch_crossref(
            query=queries["Crossref"], max_results=crossref_limit,
            project_dir=project_dir, start_year=START_YEAR, end_year=END_YEAR,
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

    # OpenAlex (supplementary — 15)
    print(f"  OpenAlex (target: {openalex_limit})...")
    oa_passed = []
    oa_manual = []
    oa_excluded = []
    try:
        oa_records = fetcher.fetch_openalex(
            query=queries["OpenAlex"], max_results=openalex_limit,
            project_dir=project_dir, start_year=START_YEAR, end_year=END_YEAR,
        )
        for r in oa_records:
            r["data_mode"] = "REAL"
            r["retrieval_status"] = "OK"
        oa_passed, oa_manual, oa_excluded = openalex_strict_filter(oa_records)
        for r in oa_passed:
            all_records.append(r)
        for r in oa_manual:
            r["_needs_manual_review"] = True
            all_records.append(r)
        api_stats["OpenAlex"] = {
            "status": "OK", "count": len(oa_records),
            "passed": len(oa_passed), "manual_review": len(oa_manual),
            "excluded": len(oa_excluded),
        }
        print(f"    {len(oa_records)} fetched → {len(oa_passed)} passed, {len(oa_manual)} manual, {len(oa_excluded)} excluded")
    except Exception as e:
        api_stats["OpenAlex"] = {"status": "FAILED", "count": 0, "error": str(e)}
        print(f"    FAILED — {e}")

    # Semantic Scholar (optional — 20)
    print(f"  Semantic Scholar (target: {ss_limit}, optional)...")
    try:
        ss_records = fetcher.fetch_semantic_scholar(
            query=queries["Semantic_Scholar"], max_results=ss_limit,
            project_dir=project_dir, start_year=START_YEAR, end_year=END_YEAR,
        )
        for r in ss_records:
            r["data_mode"] = "REAL"
            r["retrieval_status"] = "OK"
        all_records.extend(ss_records)
        api_stats["Semantic Scholar"] = {"status": "OK", "count": len(ss_records)}
        print(f"    {len(ss_records)} records (OK)")
    except Exception as e:
        api_stats["Semantic Scholar"] = {"status": "FAILED", "count": 0, "error": str(e)}
        print(f"    FAILED (429 or other) — skipping as optional")

    total_before_dedup = len(all_records)
    api_failed = sum(1 for v in api_stats.values() if v.get("status") == "FAILED")
    print(f"  Total before dedup: {total_before_dedup}")
    print()

    if not all_records:
        print("ERROR: Zero records. Aborting.")
        return project_dir

    # ── Step 4: Dedup ────────────────────────────────────────────
    print("Step 4/12: Deduplicating...")
    dedup = Deduplicator()
    cleaned = dedup.clean_records(all_records)
    unique_records, duplicates, dup_report = dedup.deduplicate(cleaned)
    dedup.save_results(project_dir, unique_records, duplicates, prefix="trial120_")
    print(f"  Unique: {len(unique_records)} | Duplicates: {len(duplicates)}")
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
        elif START_YEAR <= y <= END_YEAR:
            in_range.append(r)
        else:
            r["_year_filter_skip"] = f"year={y}"
            out_of_range.append(r)

    unique_records = in_range
    print(f"  In range: {len(in_range)} | Out of range: {len(out_of_range)}")
    print()

    # ── Step 6: Strict exclusion filter ──────────────────────────
    print("Step 6/12: Strict exclusion keyword filter (title only)...")
    unique_records, excluded_strict = apply_strict_exclusions(unique_records, preset)
    print(f"  Kept: {len(unique_records)} | Excluded: {len(excluded_strict)}")
    for ex in excluded_strict:
        print(f"    EXCLUDED [{ex.get('_exclusion_filter', '?')}]: {(ex.get('title') or '')[:80]}")
    print()

    # ── Step 7: Verify + Score + Classify ────────────────────────
    print("Step 7/12: Verify + v0.4.9 Relevance Score + Classify...")
    verifier = Verifier()
    unique_records = verifier.verify_all(unique_records)
    verifier.generate_report(project_dir)

    unique_records, improved_rel_stats = apply_improved_scoring(unique_records)

    relevance_scorer = RelevanceScorer()
    relevance_scorer.save_results(unique_records, project_dir, prefix="trial120_")
    relevance_scorer.stats = improved_rel_stats

    classifier = Classifier()
    unique_records = classifier.classify_all(unique_records)
    classifier.generate_report(project_dir)
    classifier.build_classification_matrix(unique_records, project_dir, prefix="trial120_")

    print(f"  Relevance: H={improved_rel_stats['high']} M={improved_rel_stats['medium']} L={improved_rel_stats['low']} X={improved_rel_stats['exclude']}")
    print(f"  Verified: {verifier.stats.get('verified_basic', 0)}")
    print()

    # ── Step 8: PRISMA + Candidate Pools ────────────────────────
    print("Step 8/12: PRISMA + Candidate Pools...")
    dedup_stats = {
        "total_input": total_before_dedup,
        "total_duplicates": len(duplicates),
        "unique_output": len(unique_records),
    }

    search_log = []
    for db_name, stats_data in api_stats.items():
        if stats_data.get("status") == "OK":
            search_log.append({
                "database": db_name,
                "query": queries.get(db_name, "")[:200],
                "results": stats_data.get("count", 0),
                "date": datetime.now().strftime("%Y-%m-%d"),
            })

    prisma = PRISMABuilder()
    prisma.build_prisma(unique_records, project_dir, dedup_stats=dedup_stats,
                        search_log=search_log, prefix="trial120_")

    pool_builder = CandidatePoolBuilder()
    pool_builder.build_pools(unique_records, dedup_stats=dedup_stats)
    pools_dir = project_dir / "07_candidate_pools"
    pool_builder.save_pools(pools_dir, project_config=config)

    pool_stats = pool_builder.stats
    final_pool = pool_stats.get("final_pool", len(unique_records))
    ai_pool = pool_stats.get("ai_reading_total", 0)
    print(f"  Final pool: {final_pool} | AI reading: {ai_pool}")
    print(f"  Manual review: {pool_stats.get('manual_review', 0)}")
    print()

    # ── Step 9: Direction drift + Borderline pool ────────────────
    print("Step 9/12: Direction drift + Borderline pool...")
    unique_records, drift_by_category = analyze_drift(unique_records, preset)

    drift_count = sum(1 for r in unique_records if r.get("_drift_direction") == "DRIFT")
    on_topic_count = sum(1 for r in unique_records if r.get("_drift_direction") == "ON_TOPIC")
    mixed_count = sum(1 for r in unique_records if r.get("_drift_direction") == "MIXED")
    unclear_count = sum(1 for r in unique_records if r.get("_drift_direction") == "UNCLEAR")
    total_checked = len(unique_records)
    drift_rate = drift_count / max(total_checked, 1)

    # Per-source precision
    crossref_records = [r for r in unique_records if r.get("source_database") == "Crossref"]
    openalex_records = [r for r in unique_records if r.get("source_database") == "OpenAlex"]
    ss_records_list = [r for r in unique_records if r.get("source_database") == "Semantic Scholar"]

    crossref_precision = (
        sum(1 for r in crossref_records if r.get("_drift_direction") in ("ON_TOPIC", "MIXED"))
        / max(len(crossref_records), 1)
    )
    openalex_precision = (
        sum(1 for r in openalex_records if r.get("_drift_direction") in ("ON_TOPIC", "MIXED"))
        / max(len(openalex_records), 1)
    )

    # Borderline pool
    borderline_records = build_borderline_pool(unique_records)
    borderline_count = len(borderline_records)

    print(f"  ON_TOPIC: {on_topic_count} | MIXED: {mixed_count} | DRIFT: {drift_count} | UNCLEAR: {unclear_count}")
    print(f"  Drift rate: {drift_rate:.1%} (threshold: ≤{max_drift:.0%})")
    print(f"  Crossref precision: {crossref_precision:.1%} | OpenAlex: {openalex_precision:.1%}")
    print(f"  Drift by category: arch/urban={drift_by_category['architecture_urban']} medical/nutrition={drift_by_category['medical_nutrition']} business-CE={drift_by_category['business_management_ce']} materials/eng={drift_by_category['pure_materials_engineering']}")
    print(f"  Borderline pool: {borderline_count}")
    print()

    # ── Step 10: Full Text Acquisition ───────────────────────────
    print("Step 10/12: Full-text acquisition (legal OA only)...")
    ft_stats = {}
    try:
        ft_manager = FullTextAcquisitionManager(project_dir)
        ft_results = ft_manager.run_full_acquisition(unique_records)
        ft_stats = ft_manager.stats if hasattr(ft_manager, 'stats') else {}
        print(f"  FT URL available: {ft_stats.get('full_text_url_available', 0)}")
        print(f"  Abstract only: {ft_stats.get('abstract_only', 0)}")
        print(f"  Metadata only: {ft_stats.get('metadata_only', 0)}")
    except Exception as e:
        print(f"  FT error: {e}")
    print()

    # ── Step 11: Data Quality Audit ──────────────────────────────
    print("Step 11/12: Data quality audit...")
    auditor = DataQualityAuditor()
    audit_report = auditor.audit(unique_records, {
        "requested_start": START_YEAR, "requested_end": END_YEAR,
        "out_of_range_count": len(out_of_range),
    })
    audit_dir = project_dir / "06_analysis"
    auditor.save_report(audit_report, audit_dir)
    auditor.save_xlsx(audit_report, audit_dir)
    print(f"  Quality score: {auditor.stats.get('overall_quality_score', '?')}")
    print()

    # ══════════════════════════════════════════════════════════════
    # Step 12: Statistics + Decision + Report
    # ══════════════════════════════════════════════════════════════
    print("Step 12/12: Statistics aggregation + Decision + Report...")

    sample_count = sum(1 for r in unique_records if r.get("data_mode") == "SAMPLE")
    doi_valid = sum(1 for r in unique_records if r.get("doi"))
    doi_missing = len(unique_records) - doi_valid
    years = [r.get("year") for r in unique_records if r.get("year") is not None]
    actual_year_min = min(years) if years else None
    actual_year_max = max(years) if years else None
    high_plus_medium = improved_rel_stats.get("high", 0) + improved_rel_stats.get("medium", 0)

    # ── Decision logic (v0.4.9) ──────────────────────────────────
    medical_nutrition_drift = drift_by_category.get("medical_nutrition", 0)
    architecture_drift = drift_by_category.get("architecture_urban", 0)
    medical_arch_drift_ok = (medical_nutrition_drift + architecture_drift) <= 3

    if sample_count > 0:
        decision = "NOT_READY"
        decision_reason = f"Sample data detected (count={sample_count})"
    elif total_before_dedup == 0:
        decision = "NOT_READY"
        decision_reason = "Zero records returned"
    elif final_pool < 45:
        decision = "NOT_READY"
        decision_reason = f"Final pool too small ({final_pool} < 45)"
    elif not medical_arch_drift_ok:
        decision = "ADJUST_QUERY_FIRST"
        decision_reason = f"Medical/nutrition/architecture drift too high (medical={medical_nutrition_drift}, arch={architecture_drift})"
    elif drift_rate > max_drift:
        decision = "ADJUST_QUERY_FIRST"
        decision_reason = f"Drift rate {drift_rate:.1%} > {max_drift:.0%}"
    elif final_pool >= min_pool and ai_pool >= 50 and high_plus_medium >= min_high_med and drift_rate <= max_drift:
        decision = "PROCEED_TO_AI_READING"
        decision_reason = (
            f"All criteria met: pool={final_pool}/{min_pool}, "
            f"H+M={high_plus_medium}/{min_high_med}, "
            f"AI pool={ai_pool}≥50, drift={drift_rate:.1%}≤{max_drift:.0%}"
        )
    elif final_pool >= min_pool and ai_pool >= min_ai_pool and borderline_count >= min_borderline and high_plus_medium >= min_high_med:
        decision = "PROCEED_TO_AI_READING"
        decision_reason = (
            f"Criteria met with borderline supplement: pool={final_pool}/{min_pool}, "
            f"AI={ai_pool}≥{min_ai_pool}, borderline={borderline_count}≥{min_borderline}, "
            f"H+M={high_plus_medium}/{min_high_med}, drift={drift_rate:.1%}"
        )
    elif 45 <= final_pool < 50:
        decision = "ADJUST_QUERY_FIRST"
        decision_reason = (
            f"Pool ({final_pool}) in 45-49 range with borderline={borderline_count}. "
            f"Suggest manual spot-check of borderline records."
        )
    else:
        decision = "ADJUST_QUERY_FIRST"
        decision_reason = f"Pool={final_pool}, AI={ai_pool}, needs adjustment"

    print(f"  DECISION: {decision}")
    print(f"  Reason: {decision_reason}")
    print()

    # ══════════════════════════════════════════════════════════════
    # REPORT GENERATION
    # ══════════════════════════════════════════════════════════════
    report_dir = project_dir / "00_trial_reports"
    ensure_dir(report_dir)

    # Per-source record tables
    def make_row(i, r):
        ft = r.get("full_text_acquisition_status", "unknown")
        return (
            f"| {i} | {(r.get('title') or '')[:80]} | {r.get('year', '')} | "
            f"{(r.get('journal') or '')[:40]} | {r.get('source_database', '')} | "
            f"{(r.get('doi') or '')[:30]} | {r.get('Relevance_Level', '?')} | "
            f"{r.get('_drift_direction', '?')} | {ft} |"
        )

    crossref_rows_report = []
    openalex_rows_report = []
    ss_rows_report = []
    for idx, r in enumerate(unique_records):
        db = r.get("source_database", "")
        row = make_row(idx + 1, r)
        if db == "Crossref":
            crossref_rows_report.append(row)
        elif db == "OpenAlex":
            openalex_rows_report.append(row)
        elif db == "Semantic Scholar":
            ss_rows_report.append(row)

    # Build "Reason for Inclusion" for top 50
    def reason_for_inclusion(r):
        level = r.get("Relevance_Level", "")
        direction = r.get("_drift_direction", "")
        notes = r.get("Screening_Notes", "")
        if level == "high":
            return "Core — high relevance to sustainable industrial design"
        elif level == "medium":
            return "Supporting — relevant design+sustainability context"
        elif direction == "ON_TOPIC":
            return "On-topic — industrial/product design with sustainability"
        elif direction == "MIXED":
            return "Mixed signals — requires closer reading"
        else:
            return "Candidate — may provide background or adjacent evidence"

    # Review themes (from classifier)
    def review_theme(r):
        themes = r.get("themes", r.get("Themes", ""))
        if isinstance(themes, list):
            return ", ".join(themes[:2]) if themes else "Unclassified"
        return str(themes)[:50] if themes else "Unclassified"

    # Top 50 candidate table
    top50 = sorted(unique_records, key=lambda r: (
        0 if r.get("Relevance_Level") == "high" else
        1 if r.get("Relevance_Level") == "medium" else 2
    ))[:50]

    top50_rows = []
    for i, r in enumerate(top50):
        ft_status = r.get("full_text_acquisition_status", "unknown")
        top50_rows.append(
            f"| {i+1} | {(r.get('title') or '')[:70]} | {r.get('year', '')} | "
            f"{(r.get('journal') or '')[:30]} | {r.get('source_database', '')} | "
            f"{(r.get('doi') or '')[:25]} | {r.get('Relevance_Level', '?')} | "
            f"{review_theme(r)[:30]} | {ft_status} | "
            f"{r.get('_drift_direction', '?')} | {reason_for_inclusion(r)[:50]} |"
        )

    # Borderline table
    borderline_rows = []
    for i, b in enumerate(borderline_records):
        borderline_rows.append(
            f"| {i+1} | {b['Title'][:70]} | {b['Year']} | {b['Journal / Venue'][:30]} | "
            f"{b['Reason for Borderline'][:60]} | {b['Needs Manual Check']} |"
        )

    # Helper
    def pct(count, total):
        return f"{count/total*100:.1f}%" if total > 0 else "0%"

    # ── Build report ─────────────────────────────────────────────
    report = f"""# Sustainable Industrial Design — 120 Record Trial Report

**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Project**: `{project_dir.name}`
**Version**: v{preset.get('version', '0.4.9')} — Crossref-Dominant
**Topic**: {preset_name_cn}
**Review Type**: Scoping Review | **Language**: Bilingual (CN/EN)

---

## 1. Executive Summary

| Metric | Value | Threshold | Status |
|--------|-------|-----------|--------|
| Decision | **{decision}** | — | — |
| Final candidate pool | {final_pool} | ≥ {min_pool} | {'✓' if final_pool >= min_pool else '✗'} |
| AI reading pool | {ai_pool} | ≥ {min_ai_pool} | {'✓' if ai_pool >= min_ai_pool else '✗'} |
| Borderline pool | {borderline_count} | ≥ {min_borderline} (if AI<50) | {'✓' if borderline_count >= min_borderline else '—'} |
| H+M relevance | {high_plus_medium} | ≥ {min_high_med} | {'✓' if high_plus_medium >= min_high_med else '✗'} |
| Drift rate | {drift_rate:.1%} | ≤ {max_drift:.0%} | {'✓' if drift_rate <= max_drift else '✗'} |
| Sample data | {sample_count} | = 0 | {'✓' if sample_count == 0 else '✗'} |
| Crossref precision | {crossref_precision:.1%} | — | — |
| OpenAlex precision | {openalex_precision:.1%} | — | — |

---

## 2. Retrieval Summary

| Metric | Value |
|--------|-------|
| Crossref returned | **{api_stats.get('Crossref', {}).get('count', 0)}** |
| OpenAlex returned | **{api_stats.get('OpenAlex', {}).get('count', 0)}** (passed: {api_stats.get('OpenAlex', {}).get('passed', 0)}, manual: {api_stats.get('OpenAlex', {}).get('manual_review', 0)}, excluded: {api_stats.get('OpenAlex', {}).get('excluded', 0)}) |
| Semantic Scholar returned | **{api_stats.get('Semantic Scholar', {}).get('count', 0)}** |
| API failures | {api_failed} |
| Total before dedup | **{total_before_dedup}** |
| Duplicates removed | {len(duplicates)} |
| Strict exclusion filtered | {len(excluded_strict)} |
| Final after all filters | **{len(unique_records)}** |
| Sample data count | **{sample_count}** (all real) |

### Query Strategy

**Logic**: (Group A: Industrial/Product Design) AND (Group B: Sustainable Design OR Group C: Circular Design)

**OpenAlex**: `{queries['OpenAlex'][:180]}...`
**Crossref**: OR-based, relevance-sorted, {crossref_limit} results
**S2**: Phrase-based, {ss_limit} results (optional)

---

## 3. Relevance Summary

| Metric | Value |
|--------|-------|
| **High** | {improved_rel_stats.get('high', 0)} ({pct(improved_rel_stats.get('high', 0), len(unique_records))}) |
| **Medium** | {improved_rel_stats.get('medium', 0)} ({pct(improved_rel_stats.get('medium', 0), len(unique_records))}) |
| **Low** | {improved_rel_stats.get('low', 0)} ({pct(improved_rel_stats.get('low', 0), len(unique_records))}) |
| **Exclude** | {improved_rel_stats.get('exclude', 0)} ({pct(improved_rel_stats.get('exclude', 0), len(unique_records))}) |
| **High + Medium** | **{high_plus_medium}** ({pct(high_plus_medium, len(unique_records))}) |
| **Final candidate pool** | **{final_pool}** |
| **AI reading pool** | **{ai_pool}** |
| **Borderline candidate pool** | **{borderline_count}** |

---

## 4. Source Quality Assessment

| Source | Total | ON_TOPIC | DRIFT | UNCLEAR | Precision | Recommendation |
|--------|-------|----------|-------|---------|-----------|----------------|
| **Crossref** | {len(crossref_records)} | {sum(1 for r in crossref_records if r.get('_drift_direction') == 'ON_TOPIC')} | {sum(1 for r in crossref_records if r.get('_drift_direction') == 'DRIFT')} | {sum(1 for r in crossref_records if r.get('_drift_direction') == 'UNCLEAR')} | **{crossref_precision:.1%}** | {'Primary source — good precision' if crossref_precision >= 0.75 else 'Review query'} |
| **OpenAlex** | {len(openalex_records)} | {sum(1 for r in openalex_records if r.get('_drift_direction') == 'ON_TOPIC')} | {sum(1 for r in openalex_records if r.get('_drift_direction') == 'DRIFT')} | {sum(1 for r in openalex_records if r.get('_drift_direction') == 'UNCLEAR')} | **{openalex_precision:.1%}** | {'Supplementary' if openalex_precision >= 0.20 else 'Minimal contribution — dominated by business CE'} |
| **Semantic Scholar** | {len(ss_records_list)} | {sum(1 for r in ss_records_list if r.get('_drift_direction') == 'ON_TOPIC')} | {sum(1 for r in ss_records_list if r.get('_drift_direction') == 'DRIFT')} | {sum(1 for r in ss_records_list if r.get('_drift_direction') == 'UNCLEAR')} | {'—' if len(ss_records_list) == 0 else f'{sum(1 for r in ss_records_list if r.get("_drift_direction") in ("ON_TOPIC", "MIXED")) / max(len(ss_records_list), 1):.1%}'} | {'No data — API key needed' if len(ss_records_list) == 0 else 'Supplementary'} |

---

## 5. Direction Drift

| Category | Count | Percentage |
|----------|-------|------------|
| **ON_TOPIC** | **{on_topic_count}** | {pct(on_topic_count, total_checked)} |
| MIXED | {mixed_count} | {pct(mixed_count, total_checked)} |
| DRIFT | **{drift_count}** | **{pct(drift_count, total_checked)}** |
| UNCLEAR | {unclear_count} | {pct(unclear_count, total_checked)} |
| **Drift rate** | **{drift_rate:.1%}** | Threshold: ≤ {max_drift:.0%} |

### Drift by Sub-Category

| Sub-Category | Count | Description |
|--------------|-------|-------------|
| Architecture / Urban drift | {drift_by_category['architecture_urban']} | Building, construction, urban planning |
| Medical / Nutrition drift | {drift_by_category['medical_nutrition']} | Clinical, patient, food, disease |
| Business / Management CE drift | {drift_by_category['business_management_ce']} | Supply chain, business models, consumer behaviour |
| Pure Materials / Engineering drift | {drift_by_category['pure_materials_engineering']} | Battery, catalysis, agriculture, water |

---

## 6. Full-Text Acquisition (Legal OA Only)

| Metric | Value |
|--------|-------|
| Full text downloaded | {ft_stats.get('full_text_downloaded', 0)} |
| Full text URL available (OA) | **{ft_stats.get('full_text_url_available', 0)}** |
| Abstract only | {ft_stats.get('abstract_only', 0)} |
| Metadata only | {ft_stats.get('metadata_only', 0)} |
| Inaccessible full text | {ft_stats.get('inaccessible_full_text', 0)} |

---

## 7. Top 50 Candidate Records

| # | Title | Year | Journal | Source | DOI | Relevance | Theme | FT | Direction | Reason |
|---|-------|------|---------|--------|-----|-----------|-------|----|-----------|--------|
{chr(10).join(top50_rows) if top50_rows else '| — | No records | — | — | — | — | — | — | — | — | — |'}

---

## 8. Borderline Records

| # | Title | Year | Journal | Reason | Manual Check |
|---|-------|------|---------|--------|--------------|
{chr(10).join(borderline_rows) if borderline_rows else '| — | No borderline records identified | — | — | — | — |'}

---

## 9. Crossref Results (All)

| # | Title | Year | Journal | Source | DOI | Relevance | Direction | FT |
|---|-------|------|---------|--------|-----|-----------|-----------|----|
{chr(10).join(crossref_rows_report) if crossref_rows_report else '| — | No Crossref results | — | — | — | — | — | — | — |'}

---

## 10. OpenAlex Results (Post-Filter)

| # | Title | Year | Journal | Source | DOI | Relevance | Direction | FT |
|---|-------|------|---------|--------|-----|-----------|-----------|----|
{chr(10).join(openalex_rows_report) if openalex_rows_report else '| — | No OpenAlex results after filter | — | — | — | — | — | — | — |'}

---

## 11. Decision

**{decision}**

**Reason**: {decision_reason}

### Criteria Check

| Criterion | Value | Threshold | Pass |
|-----------|-------|-----------|------|
| Sample data = 0 | {sample_count} | = 0 | {'✓' if sample_count == 0 else '✗'} |
| Year range | {actual_year_min}–{actual_year_max} | {START_YEAR}–{END_YEAR} | {'✓' if actual_year_min and actual_year_min >= START_YEAR else '✗'} |
| Final pool ≥ {min_pool} | {final_pool} | ≥ {min_pool} | {'✓' if final_pool >= min_pool else '✗'} |
| AI pool ≥ {min_ai_pool} | {ai_pool} | ≥ {min_ai_pool} | {'✓' if ai_pool >= min_ai_pool else '✗'} |
| Borderline ≥ {min_borderline} | {borderline_count} | ≥ {min_borderline} | {'✓' if borderline_count >= min_borderline else '—'} |
| H+M ≥ {min_high_med} | {high_plus_medium} | ≥ {min_high_med} | {'✓' if high_plus_medium >= min_high_med else '✗'} |
| Drift rate ≤ {max_drift:.0%} | {drift_rate:.1%} | ≤ {max_drift:.0%} | {'✓' if drift_rate <= max_drift else '✗'} |
| Medical/arch drift low | med={medical_nutrition_drift} arch={architecture_drift} | ≤ 3 combined | {'✓' if medical_arch_drift_ok else '✗'} |

### Next Actions

"""
    if decision == "PROCEED_TO_AI_READING":
        report += f"""1. Trial successful. Proceed to AI reading phase.
2. AI reading pool: {ai_pool} papers ready for systematic review.
3. Borderline pool: {borderline_count} papers available for manual spot-check.
4. Full-text acquisition: {ft_stats.get('full_text_url_available', 0)} papers have legal OA access.
"""
    elif decision == "ADJUST_QUERY_FIRST":
        report += f"""1. Adjust query strategy before proceeding to AI reading.
2. Final pool ({final_pool}) needs to reach ≥{min_pool}.
3. Borderline pool ({borderline_count}) can supplement with manual spot-checking.
4. Consider: further source allocation tuning, exclusion refinements, or manual review.
"""
    else:
        report += """1. Fundamental issues detected — review retrieval strategy.
2. Check API availability and network connectivity.
3. Verify keyword groups and exclusion terms.
"""

    report += f"""
---

*Generated by Design Review Workflow v{preset.get('version', '0.4.9')} — 120-Record Trial Runner*
*Crossref-Dominant allocation: {crossref_limit}/{openalex_limit}/{ss_limit}*
*Real API calls on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""

    # ── Write report ──────────────────────────────────────────────
    report_path = report_dir / "sustainable_industrial_design_120_record_trial_report.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"  Saved: {report_path}")

    # ── Decision JSON ─────────────────────────────────────────────
    decision_data = {
        "trial_topic": preset_name_cn,
        "trial_date": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
        "project_id": project_dir.name,
        "version": preset.get("version", "0.4.9"),
        "sample_data_count": sample_count,
        "retrieval_summary": {
            "crossref_returned": api_stats.get("Crossref", {}).get("count", 0),
            "openalex_returned": api_stats.get("OpenAlex", {}).get("count", 0),
            "openalex_passed": api_stats.get("OpenAlex", {}).get("passed", 0),
            "openalex_manual": api_stats.get("OpenAlex", {}).get("manual_review", 0),
            "openalex_excluded": api_stats.get("OpenAlex", {}).get("excluded", 0),
            "semantic_scholar_returned": api_stats.get("Semantic Scholar", {}).get("count", 0),
            "api_failed": api_failed,
            "total_before_dedup": total_before_dedup,
            "duplicates_removed": len(duplicates),
            "strict_exclusions": len(excluded_strict),
            "final_after_filters": len(unique_records),
        },
        "relevance": {
            "high": improved_rel_stats.get("high", 0),
            "medium": improved_rel_stats.get("medium", 0),
            "low": improved_rel_stats.get("low", 0),
            "exclude": improved_rel_stats.get("exclude", 0),
            "high_plus_medium": high_plus_medium,
        },
        "candidate_pools": {
            "final_candidate_pool": final_pool,
            "ai_reading_pool": ai_pool,
            "borderline_pool": borderline_count,
            "manual_review": pool_stats.get("manual_review", 0),
        },
        "direction_drift": {
            "on_topic": on_topic_count,
            "mixed": mixed_count,
            "drift": drift_count,
            "unclear": unclear_count,
            "drift_rate": round(drift_rate, 4),
            "by_category": drift_by_category,
        },
        "source_precision": {
            "crossref": round(crossref_precision, 4),
            "openalex": round(openalex_precision, 4),
        },
        "full_text": {
            "downloaded": ft_stats.get("full_text_downloaded", 0),
            "url_available": ft_stats.get("full_text_url_available", 0),
            "abstract_only": ft_stats.get("abstract_only", 0),
            "metadata_only": ft_stats.get("metadata_only", 0),
        },
        "decision": decision,
        "decision_reason": decision_reason,
    }
    decision_path = report_dir / "sustainable_industrial_design_120_record_trial_decision.json"
    with open(decision_path, "w", encoding="utf-8") as f:
        json.dump(decision_data, f, ensure_ascii=False, indent=2)
    print(f"  Saved: {decision_path}")

    # ── Excel tables ──────────────────────────────────────────────
    try:
        import pandas as pd

        # Main table
        df_main = pd.DataFrame([{
            "ID": i + 1,
            "Title": r.get("title", ""),
            "Year": r.get("year"),
            "Journal": r.get("journal", ""),
            "Source": r.get("source_database", ""),
            "DOI": r.get("doi", ""),
            "Relevance_Level": r.get("Relevance_Level", ""),
            "Relevance_Score": r.get("Relevance_Score", 0),
            "Direction": r.get("_drift_direction", ""),
            "FT_Status": r.get("full_text_acquisition_status", ""),
            "Screening_Notes": r.get("Screening_Notes", ""),
        } for i, r in enumerate(unique_records)])
        df_main.to_excel(report_dir / "sustainable_industrial_design_120_record_trial_table.xlsx", index=False)

        # Borderline table
        if borderline_records:
            df_bl = pd.DataFrame(borderline_records)
            df_bl.to_excel(report_dir / "borderline_candidate_pool.xlsx", index=False)
            print(f"  Saved: {report_dir / 'borderline_candidate_pool.xlsx'}")

        print(f"  Saved: {report_dir / 'sustainable_industrial_design_120_record_trial_table.xlsx'}")
    except Exception as e:
        print(f"  XLSX save error: {e}")

    # ══════════════════════════════════════════════════════════════
    # FINAL SUMMARY
    # ══════════════════════════════════════════════════════════════
    print()
    print("=" * 70)
    print("  120-RECORD TRIAL v0.4.9 COMPLETE")
    print("=" * 70)
    print(f"  Decision: {decision}")
    print(f"  Pool: {final_pool}/{min_pool} | H+M: {high_plus_medium}/{min_high_med}")
    print(f"  AI pool: {ai_pool}/{min_ai_pool} | Borderline: {borderline_count}")
    print(f"  Drift: {drift_rate:.1%} (max {max_drift:.0%})")
    print(f"  Crossref precision: {crossref_precision:.1%}")
    print(f"  Project: {project_dir}")
    print(f"  Reports: {report_dir}")
    print("=" * 70)

    return project_dir


if __name__ == "__main__":
    main()
