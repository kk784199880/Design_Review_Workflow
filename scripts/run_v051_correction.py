#!/usr/bin/env python3
"""
v0.5.1 — Evidence Level Correction & Batch-01 Pilot Readiness.

Corrects v0.5.0 misclassification where 40 papers were marked full_text
despite 0 PDF downloads and 0 extracted full texts.

Usage:
    python scripts/run_v051_correction.py
"""

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
from src.utils import ensure_dir

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

PROJECT_DIR = Path(
    "F:/BaiduNetdiskWorkspace/08、项目开发/文献综述工作流/Design_Review_Workflow/"
    "projects/20260628_153515_Sustainable_Industrial_Design"
)
POOL_PATH = PROJECT_DIR / "07_candidate_pools" / "ai_reading_pool.xlsx"
POOL_UPDATED_PATH = PROJECT_DIR / "07_candidate_pools" / "ai_reading_pool_v050_updated.xlsx"
BATCH_SIZE = 5
RANDOM_SEED = 42

# ---------------------------------------------------------------------------
# Reclassification logic
# ---------------------------------------------------------------------------

def check_has_local_pdf(record: Dict) -> bool:
    """Check if a PDF actually exists on disk."""
    local_path = str(record.get("full_text_local_path", "")).strip()
    if not local_path or local_path in ("nan", "None", ""):
        return False
    p = Path(local_path)
    return p.exists() and p.stat().st_size > 0


def check_has_extracted_text(record: Dict) -> bool:
    """Check if full text has been extracted into the record."""
    ft = str(record.get("extracted_full_text", "")).strip()
    return len(ft) > 200  # minimum meaningful text


def check_has_full_text_in_prompt(record: Dict) -> bool:
    """Check if full text content exists in batch prompt (not just abstract)."""
    # This would require the prompt to include full text beyond abstract+metadata
    return False  # v0.5.0 prompts only contain metadata + abstract


def reclassify_acquisition_status(record: Dict) -> str:
    """Reclassify based on what we actually have."""
    has_pdf = check_has_local_pdf(record)
    has_text = check_has_extracted_text(record)
    has_url = bool(str(record.get("pdf_url", "")).strip() not in ("", "nan", "None"))
    has_abstract = len(str(record.get("abstract", "")).strip()) >= 50

    if has_pdf or has_text:
        return "full_text_downloaded"
    elif has_url:
        return "full_text_url_available"
    elif has_abstract:
        return "abstract_only"
    else:
        return "metadata_only"


def reclassify_ai_reading_level(record: Dict) -> str:
    """Determine actual AI reading level based on what's accessible."""
    status = record.get("full_text_acquisition_status", "")
    has_pdf = check_has_local_pdf(record)
    has_text = check_has_extracted_text(record)
    has_abstract = len(str(record.get("abstract", "")).strip()) >= 50

    if has_pdf or has_text:
        return "full_text"
    elif status == "full_text_url_available":
        return "full_text_url_available"  # NEW level — URL exists but content not verified
    elif has_abstract:
        return "abstract_only"
    else:
        return "metadata_only"


def reclassify_evidence_use_level(record: Dict) -> str:
    """Derive evidence use level from actual reading capability."""
    reading_level = record.get("ai_reading_level", "metadata_only")
    relevance = record.get("Relevance_Level", "low")
    has_pdf = check_has_local_pdf(record)
    has_text = check_has_extracted_text(record)

    # Only truly full_text papers can be core_evidence
    if reading_level == "full_text" and (has_pdf or has_text):
        if relevance == "high":
            return "core_evidence"
        else:
            return "supporting_evidence"

    # URL-available papers: downgraded to supporting at best
    elif reading_level == "full_text_url_available":
        if relevance == "high":
            return "supporting_evidence"
        else:
            return "trend_only"

    # Abstract-only papers
    elif reading_level == "abstract_only":
        if relevance in ("high", "medium"):
            return "supporting_evidence"
        else:
            return "trend_only"

    # Metadata-only: can't be used for claims
    else:
        return "metadata_only"


# ═══════════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════════

def main():
    print()
    print("=" * 70)
    print("  v0.5.1 — Evidence Level Correction")
    print("  Sustainable Industrial Design")
    print("=" * 70)

    # ── Step 1: Load the v0.5.0 updated pool ──────────────────────────
    if POOL_UPDATED_PATH.exists():
        src_path = POOL_UPDATED_PATH
        print(f"\nLoading from v0.5.0 updated: {src_path.name}")
    else:
        src_path = POOL_PATH
        print(f"\nLoading from original pool: {src_path.name}")

    df = pd.read_excel(src_path)
    records = df.to_dict("records")
    print(f"  Loaded {len(records)} records")

    # ── Step 2: Audit current state ───────────────────────────────────
    old_full_text = sum(1 for r in records if r.get("ai_reading_level") == "full_text")
    old_core = sum(1 for r in records if r.get("evidence_use_level") == "core_evidence")
    old_ft_downloaded = sum(1 for r in records if r.get("full_text_acquisition_status") == "full_text_downloaded")
    old_ft_url = sum(1 for r in records if r.get("full_text_acquisition_status") == "full_text_url_available")

    print(f"\n  BEFORE correction:")
    print(f"    ai_reading_level=full_text:    {old_full_text}")
    print(f"    evidence_use_level=core_evidence: {old_core}")
    print(f"    acq_status=full_text_downloaded: {old_ft_downloaded}")
    print(f"    acq_status=full_text_url_available: {old_ft_url}")

    # ── Step 3: Check PDFs on disk ────────────────────────────────────
    pdfs_on_disk = 0
    for r in records:
        if check_has_local_pdf(r):
            pdfs_on_disk += 1
    print(f"\n    PDFs actually on disk: {pdfs_on_disk}")

    # ── Step 4: Reclassify every record ───────────────────────────────
    for r in records:
        # Ensure required fields exist
        if "full_text_local_path" not in r:
            r["full_text_local_path"] = ""
        if "extracted_full_text" not in r:
            r["extracted_full_text"] = ""

        # Fix: if full_text_downloaded but no local PDF, downgrade
        old_status = r.get("full_text_acquisition_status", "")
        has_pdf = check_has_local_pdf(r)
        has_url = bool(str(r.get("pdf_url", "")).strip() not in ("", "nan", "None"))

        if old_status == "full_text_downloaded" and not has_pdf:
            # Was marked downloaded but no actual PDF exists
            if has_url:
                r["full_text_acquisition_status"] = "full_text_url_available"
            else:
                has_abs = len(str(r.get("abstract", "")).strip()) >= 50
                r["full_text_acquisition_status"] = "abstract_only" if has_abs else "metadata_only"

        # Recalculate AI reading level
        r["ai_reading_level"] = reclassify_ai_reading_level(r)

        # Recalculate evidence use level
        r["evidence_use_level"] = reclassify_evidence_use_level(r)

        # Set PDF download status
        if check_has_local_pdf(r):
            r["pdf_download_status"] = "downloaded"
        elif r.get("full_text_acquisition_status") == "full_text_url_available":
            r["pdf_download_status"] = "url_only_not_downloaded"
        else:
            r["pdf_download_status"] = "not_available"

        # Set has_extracted_full_text flag
        r["has_extracted_full_text"] = check_has_extracted_text(r)

    # ── Step 5: Count after correction ────────────────────────────────
    new_ft = sum(1 for r in records if r.get("ai_reading_level") == "full_text")
    new_ft_url = sum(1 for r in records if r.get("ai_reading_level") == "full_text_url_available")
    new_abs = sum(1 for r in records if r.get("ai_reading_level") == "abstract_only")
    new_meta = sum(1 for r in records if r.get("ai_reading_level") == "metadata_only")
    new_core = sum(1 for r in records if r.get("evidence_use_level") == "core_evidence")
    new_supporting = sum(1 for r in records if r.get("evidence_use_level") == "supporting_evidence")
    new_trend = sum(1 for r in records if r.get("evidence_use_level") == "trend_only")
    new_meta_ev = sum(1 for r in records if r.get("evidence_use_level") == "metadata_only")

    print(f"\n  AFTER correction:")
    print(f"    ai_reading_level=full_text:             {new_ft}")
    print(f"    ai_reading_level=full_text_url_available: {new_ft_url}")
    print(f"    ai_reading_level=abstract_only:          {new_abs}")
    print(f"    ai_reading_level=metadata_only:          {new_meta}")
    print(f"    evidence_use_level=core_evidence:        {new_core}")
    print(f"    evidence_use_level=supporting_evidence:  {new_supporting}")
    print(f"    evidence_use_level=trend_only:           {new_trend}")
    print(f"    evidence_use_level=metadata_only:        {new_meta_ev}")

    # ── Step 6: Save corrected pool ───────────────────────────────────
    df_out = pd.DataFrame(records)
    output_path = PROJECT_DIR / "07_candidate_pools" / "ai_reading_pool_v051_corrected.xlsx"
    df_out.to_excel(output_path, index=False)
    print(f"\n  Saved corrected pool: {output_path}")

    # Also update the original ai_reading_pool.xlsx with the corrected version
    orig_path = POOL_PATH
    df_out.to_excel(orig_path, index=False)
    print(f"  Updated original pool: {orig_path}")

    # ── Step 7: Summary stats for report ──────────────────────────────
    stats = {
        "total": len(records),
        "old_full_text": old_full_text,
        "old_core_evidence": old_core,
        "old_ft_downloaded": old_ft_downloaded,
        "old_ft_url": old_ft_url,
        "new_full_text": new_ft,
        "new_full_text_url_available": new_ft_url,
        "new_abstract_only": new_abs,
        "new_metadata_only": new_meta,
        "new_core_evidence": new_core,
        "new_supporting_evidence": new_supporting,
        "new_trend_only": new_trend,
        "new_metadata_only_evidence": new_meta_ev,
        "pdfs_on_disk": pdfs_on_disk,
        "records": records,
    }

    # Print summary
    print("\n" + "=" * 70)
    print("  Reclassification Summary")
    print("=" * 70)
    print(f"  full_text:              {old_full_text} → {new_ft}  (only if PDF downloaded or text extracted)")
    print(f"  full_text_url_available: N/A → {new_ft_url}  (URL exists but no local content)")
    print(f"  core_evidence:          {old_core} → {new_core}")
    print(f"  supporting_evidence:    N/A → {new_supporting}")
    print(f"  trend_only:             N/A → {new_trend}")
    print(f"  metadata_only:          N/A → {new_meta_ev}")
    print("=" * 70)

    return stats


if __name__ == "__main__":
    stats = main()
    # Write stats as JSON for use by subsequent steps
    stats_path = PROJECT_DIR / "10_ai_reading" / "summary_reports" / "v051_correction_stats.json"
    ensure_dir(stats_path.parent)
    stats_out = {k: v for k, v in stats.items() if k != "records"}
    with open(stats_path, "w", encoding="utf-8") as f:
        json.dump(stats_out, f, ensure_ascii=False, indent=2, default=str)
    print(f"\n  Stats saved: {stats_path}")
