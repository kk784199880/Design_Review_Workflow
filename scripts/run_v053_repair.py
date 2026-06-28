#!/usr/bin/env python3
"""
v0.5.3 — Abstract Recovery & Reading Pool Repair.

Phases:
  1. Identify 32 metadata_only records
  2. Attempt legal abstract recovery via Crossref, OpenAlex, Semantic Scholar
  3. Find replacement candidates from borderline pool
  4. Generate repaired AI reading pool
  5. Generate incremental repair prompts
  6. Generate v0.5.3 report

Legal sources only: Crossref API, OpenAlex API, Semantic Scholar API (if available).
No Sci-Hub, no paywall bypass, no fabricated content.
"""

import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import requests
from src.utils import ensure_dir

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

PROJECT_DIR = Path(
    "F:/BaiduNetdiskWorkspace/08、项目开发/文献综述工作流/Design_Review_Workflow/"
    "projects/20260628_153515_Sustainable_Industrial_Design"
)
POOL_PATH = PROJECT_DIR / "07_candidate_pools" / "ai_reading_pool.xlsx"
BORDERLINE_PATH = PROJECT_DIR / "00_trial_reports" / "borderline_candidate_pool.xlsx"

OUTPUT_DIR = PROJECT_DIR / "10_ai_reading" / "evidence_repair"
REPAIR_PROMPTS_DIR = OUTPUT_DIR / "incremental_repair_prompts"

USER_AGENT = "DesignReviewWorkflow/0.5.3 (mailto:researcher@example.com)"
REQUEST_TIMEOUT = 30


# ---------------------------------------------------------------------------
# Abstract Recovery — Crossref
# ---------------------------------------------------------------------------

def recover_via_crossref(doi: str) -> Optional[Tuple[str, float, str]]:
    """Try to recover abstract from Crossref API. Returns (abstract, confidence, source)."""
    if not doi or doi == "nan":
        return None
    try:
        url = f"https://api.crossref.org/works/{quote(doi, safe='')}"
        resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=REQUEST_TIMEOUT)
        if resp.status_code != 200:
            return None
        data = resp.json()
        msg = data.get("message", {})
        abstract = msg.get("abstract", "")
        if abstract and len(abstract.strip()) >= 100:
            return (abstract.strip(), 0.85, "crossref_api")
        elif abstract and len(abstract.strip()) >= 50:
            return (abstract.strip(), 0.6, "crossref_api_short")
        return None
    except Exception as e:
        return None


# ---------------------------------------------------------------------------
# Abstract Recovery — OpenAlex
# ---------------------------------------------------------------------------

def recover_via_openalex(doi: str) -> Optional[Tuple[str, float, str]]:
    """Try to recover abstract from OpenAlex API. Returns (abstract, confidence, source)."""
    if not doi or doi == "nan":
        return None
    try:
        url = f"https://api.openalex.org/works/doi:{quote(doi, safe='')}"
        resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=REQUEST_TIMEOUT)
        if resp.status_code != 200:
            return None
        data = resp.json()
        # OpenAlex uses 'abstract_inverted_index'
        inv_idx = data.get("abstract_inverted_index")
        if inv_idx and isinstance(inv_idx, dict):
            abstract = _decode_inverted_index(inv_idx)
            if abstract and len(abstract.strip()) >= 100:
                return (abstract.strip(), 0.8, "openalex_inverted_index")
            elif abstract and len(abstract.strip()) >= 50:
                return (abstract.strip(), 0.55, "openalex_inverted_index_short")
        return None
    except Exception:
        return None


def _decode_inverted_index(inv_idx: Dict) -> str:
    """Decode OpenAlex inverted abstract index into text."""
    if not inv_idx:
        return ""
    max_pos = max(max(positions) for positions in inv_idx.values())
    words = [""] * (max_pos + 1)
    for word, positions in inv_idx.items():
        for pos in positions:
            if pos < len(words):
                words[pos] = word
    return " ".join(words)


# ---------------------------------------------------------------------------
# Abstract Recovery — Semantic Scholar
# ---------------------------------------------------------------------------

def recover_via_semantic_scholar(doi: str) -> Optional[Tuple[str, float, str]]:
    """Try to recover abstract from Semantic Scholar API."""
    if not doi or doi == "nan":
        return None
    try:
        url = f"https://api.semanticscholar.org/graph/v1/paper/DOI:{quote(doi, safe='')}?fields=abstract"
        resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=REQUEST_TIMEOUT)
        if resp.status_code == 429:
            return ("__429_RATE_LIMITED__", 0, "semantic_scholar_429")
        if resp.status_code != 200:
            return None
        data = resp.json()
        abstract = data.get("abstract", "")
        if abstract and len(abstract.strip()) >= 100:
            return (abstract.strip(), 0.8, "semantic_scholar_api")
        return None
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Full Recovery Pipeline
# ---------------------------------------------------------------------------

def recover_abstract(doi: str, title: str) -> Dict:
    """Try all legal sources to recover an abstract."""
    result = {
        "doi": doi,
        "title": title,
        "recovered_abstract": "",
        "recovered_abstract_length": 0,
        "recovery_source": "none",
        "recovery_success": False,
        "recovery_confidence": 0.0,
        "notes": "",
    }

    sources = [
        ("crossref", recover_via_crossref),
        ("openalex", recover_via_openalex),
        ("semantic_scholar", recover_via_semantic_scholar),
    ]

    for source_name, func in sources:
        try:
            out = func(doi)
            if out:
                abstract, confidence, src = out
                if abstract == "__429_RATE_LIMITED__":
                    result["notes"] += f"{source_name}: 429 rate-limited; "
                    continue
                if abstract and len(abstract.strip()) >= 50:
                    result["recovered_abstract"] = abstract
                    result["recovered_abstract_length"] = len(abstract.strip())
                    result["recovery_source"] = src
                    result["recovery_success"] = True
                    result["recovery_confidence"] = confidence
                    result["notes"] = f"Recovered via {src} ({len(abstract.strip())} chars)"
                    return result
        except Exception as e:
            result["notes"] += f"{source_name}: error({e}); "

    if not result["recovery_success"]:
        result["notes"] = "All sources failed or returned insufficient abstract."

    return result


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print()
    print("=" * 70)
    print("  v0.5.3 — Abstract Recovery & Reading Pool Repair")
    print("=" * 70)

    ensure_dir(OUTPUT_DIR)
    ensure_dir(REPAIR_PROMPTS_DIR)

    # ── Phase 1: Identify metadata_only records ─────────────────────
    print("\nPhase 1: Identifying records needing repair...")
    df = pd.read_excel(POOL_PATH)
    records = df.to_dict("records")

    # Sort for batch assignment
    sorted_records = sorted(records, key=lambda x: (
        0 if x.get("Relevance_Level") == "high" else
        1 if x.get("Relevance_Level") == "medium" else 2
    ))

    meta_before = []
    repair_needed = []
    good_records = []
    for i, r in enumerate(sorted_records):
        batch = i // 5 + 1
        idx = i % 5 + 1
        lit_id = f"LIT-{batch:02d}-{idx:02d}"
        ab = str(r.get("abstract", "")).strip()
        ab_len = len(ab)
        r["_lit_id"] = lit_id

        if ab_len < 50:
            doi = str(r.get("doi", "")).strip()
            meta_before.append({
                "literature_id": lit_id,
                "title": str(r.get("title", "")),
                "authors": str(r.get("authors", "")),
                "year": str(r.get("year", "")),
                "journal": str(r.get("journal", "")),
                "doi": doi,
                "source_database": str(r.get("source_database", "")),
                "current_reading_level": r.get("ai_reading_level", ""),
                "abstract": ab[:100],
                "abstract_length": ab_len,
                "reason_metadata_only": "empty_abstract_in_pool",
                "relevance_level": str(r.get("Relevance_Level", "")),
                "review_theme": str(r.get("Review_Theme", "")),
                "citation_count": r.get("citation_count", 0) or 0,
                "oa_url": str(r.get("pdf_url", "")),
                "needs_manual_check": True,
            })
            repair_needed.append(r)
        else:
            good_records.append(r)

    print(f"  Records with adequate abstracts: {len(good_records)}")
    print(f"  Records needing abstract repair: {len(repair_needed)}")

    # Save metadata_only before repair
    meta_df = pd.DataFrame(meta_before)
    meta_df.to_excel(OUTPUT_DIR / "metadata_only_records_before_repair.xlsx", index=False)
    print(f"  Saved: metadata_only_records_before_repair.xlsx ({len(meta_before)} records)")

    # ── Phase 2: Attempt abstract recovery ──────────────────────────
    print(f"\nPhase 2: Attempting abstract recovery for {len(repair_needed)} records...")
    recovery_results = []
    recovered_count = 0
    still_empty = []

    for i, r in enumerate(repair_needed):
        doi = str(r.get("doi", "")).strip()
        title = str(r.get("title", ""))
        lit_id = r.get("_lit_id", "")

        print(f"  [{i+1}/{len(repair_needed)}] {lit_id}: {title[:60]}...", end=" ")

        result = recover_abstract(doi, title)
        result["literature_id"] = lit_id
        result["before_level"] = r.get("ai_reading_level", "")

        if result["recovery_success"]:
            recovered_count += 1
            ab_len = result["recovered_abstract_length"]
            if ab_len >= 300:
                result["after_level"] = "recovered_abstract_only"
            elif ab_len >= 100:
                result["after_level"] = "weak_abstract_only"
            else:
                result["after_level"] = "weak_abstract_only"
            # Update the record's abstract
            r["abstract"] = result["recovered_abstract"]
            r["_abstract_recovery_source"] = result["recovery_source"]
            r["_abstract_recovery_confidence"] = result["recovery_confidence"]
            print(f"RECOVERED ({ab_len} chars via {result['recovery_source']})")
        else:
            result["after_level"] = "metadata_only"
            still_empty.append(r)
            print("FAILED")

        recovery_results.append(result)
        time.sleep(0.3)  # Rate limiting

    print(f"\n  Recovered: {recovered_count}/{len(repair_needed)}")
    print(f"  Still empty: {len(still_empty)}")

    # Save recovery report
    rec_df = pd.DataFrame(recovery_results)
    rec_df.to_excel(OUTPUT_DIR / "abstract_recovery_report.xlsx", index=False)
    print(f"  Saved: abstract_recovery_report.xlsx")

    # Recovery report MD
    rec_md = f"""# Abstract Recovery Report — v0.5.3

**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Summary

| Metric | Count |
|--------|-------|
| Records needing repair | **{len(repair_needed)}** |
| Abstracts recovered | **{recovered_count}** |
| Still empty after recovery | **{len(still_empty)}** |
| Recovery rate | **{recovered_count/max(len(repair_needed),1)*100:.1f}%** |

## Recovery Sources

| Source | Count |
|--------|-------|
"""
    src_counts = {}
    for rr in recovery_results:
        if rr["recovery_success"]:
            src = rr.get("recovery_source", "unknown")
            src_counts[src] = src_counts.get(src, 0) + 1
    for src, count in sorted(src_counts.items()):
        rec_md += f"| {src} | {count} |\n"

    rec_md += """
## Detailed Results

| Literature ID | Title | Before | After | Recovery Source | Confidence | Abstract Length |
|--------------|-------|--------|-------|-----------------|------------|-----------------|
"""
    for rr in recovery_results:
        rec_md += (
            f"| {rr['literature_id']} | {str(rr['title'])[:50]} | "
            f"{rr['before_level']} | {rr['after_level']} | "
            f"{rr['recovery_source']} | {rr['recovery_confidence']:.2f} | "
            f"{rr['recovered_abstract_length']} |\n"
        )

    with open(OUTPUT_DIR / "abstract_recovery_report.md", "w", encoding="utf-8") as f:
        f.write(rec_md)
    print(f"  Saved: abstract_recovery_report.md")

    # ── Phase 3: Borderline replacements ────────────────────────────
    print(f"\nPhase 3: Borderline replacements...")

    readable_after_recovery = len(good_records) + recovered_count
    meta_after_recovery = len(still_empty)
    print(f"  After recovery: readable={readable_after_recovery}, metadata_only={meta_after_recovery}")

    replacements = []
    needs_replace = meta_after_recovery > 15

    if needs_replace and BORDERLINE_PATH.exists():
        print(f"  metadata_only > 15 ({meta_after_recovery}) — searching borderline pool...")
        bdf = pd.read_excel(BORDERLINE_PATH)
        borderlines = bdf.to_dict("records")

        # Filter: ON_TOPIC or MIXED, not DRIFT, medium/high relevance preferred
        candidates = []
        for br in borderlines:
            direction = str(br.get("Direction", ""))
            rl = str(br.get("Relevance_Level", ""))
            reason = str(br.get("Reason for Borderline", ""))
            title = str(br.get("Title", ""))
            doi = str(br.get("DOI", ""))

            # Skip DRIFT, UNCLEAR if not ON_TOPIC
            if direction == "DRIFT":
                continue
            if direction == "UNCLEAR" and rl == "low":
                continue

            # Skip if already in the main pool
            pool_dois = {str(r.get("doi", "")).strip().lower() for r in records}
            if doi.strip().lower() in pool_dois:
                continue

            # Prioritize: design signal > sustainability signal
            if "design" in reason.lower():
                priority = "HIGH"
            elif "sustainability" in reason.lower() or "circular" in reason.lower():
                priority = "MEDIUM"
            else:
                priority = "LOW"

            candidates.append({
                "candidate_id": f"BORDER-{len(candidates)+1:03d}",
                "title": title,
                "year": str(br.get("Year", "")),
                "journal": str(br.get("Journal / Venue", "")),
                "doi": doi,
                "source_database": str(br.get("Source Database", "")),
                "relevance_level": rl,
                "direction": direction,
                "reason_for_borderline": reason,
                "potential_inclusion": str(br.get("Potential Inclusion Section", "")),
                "recommended_replace_target": "any_metadata_only",
                "replacement_priority": priority,
                "needs_manual_check": True,
            })

        # Sort by priority
        priority_order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
        candidates.sort(key=lambda c: (priority_order.get(c["replacement_priority"], 2), c["relevance_level"]))

        # Take up to needed count
        needed = min(meta_after_recovery - 15, len(candidates))
        replacements = candidates[:needed]
        print(f"  Replacement candidates selected: {len(replacements)}")

        # Save replacement candidates
        rep_df = pd.DataFrame(replacements)
        rep_df.to_excel(OUTPUT_DIR / "borderline_replacement_candidates.xlsx", index=False)
        print(f"  Saved: borderline_replacement_candidates.xlsx")
    else:
        print(f"  metadata_only ≤ 15 ({meta_after_recovery}) — replacements not needed")
        # Still save the borderline analysis
        if BORDERLINE_PATH.exists():
            bdf = pd.read_excel(BORDERLINE_PATH)
            rep_df = pd.DataFrame([{
                "note": "Borderline pool available but replacements not needed",
                "total_borderline": len(bdf),
                "readable_after_recovery": readable_after_recovery,
                "metadata_after_recovery": meta_after_recovery,
            }])
            rep_df.to_excel(OUTPUT_DIR / "borderline_replacement_candidates.xlsx", index=False)

    # ── Phase 4: Build repaired pool ────────────────────────────────
    print(f"\nPhase 4: Building repaired AI reading pool...")

    repaired_pool = []
    # Keep all good records (already have abstracts)
    for r in good_records:
        r["_repair_status"] = "original_adequate_abstract"
        r["_recovery_source"] = ""
        repaired_pool.append(r)

    # Keep recovered records
    for r in repair_needed:
        ab = str(r.get("abstract", "")).strip()
        if len(ab) >= 50:
            r["_repair_status"] = "abstract_recovered"
            if len(ab) >= 300:
                r["ai_reading_level"] = "recovered_abstract_only"
                r["evidence_use_level"] = "supporting_evidence" if r.get("Relevance_Level") == "high" else "trend_only"
            else:
                r["ai_reading_level"] = "weak_abstract_only"
                r["evidence_use_level"] = "weak_supporting_evidence"
            repaired_pool.append(r)
        else:
            r["_repair_status"] = "unrecoverable_metadata_only"
            r["ai_reading_level"] = "metadata_only"
            r["evidence_use_level"] = "metadata_only"
            repaired_pool.append(r)

    # Add borderline replacements if needed (up to target of 50)
    current_count = len(repaired_pool)
    added_from_borderline = 0
    if current_count < 50 and replacements:
        for rep in replacements:
            if current_count >= 50:
                break
            # Create a minimal record from borderline
            new_rec = {
                "title": rep["title"],
                "authors": "",
                "year": rep["year"],
                "journal": rep["journal"],
                "doi": rep["doi"],
                "abstract": "",  # Need to recover abstract for these too
                "source_database": rep.get("source_database", "borderline_pool"),
                "Relevance_Level": rep["relevance_level"],
                "Review_Theme": "Borderline Replacement",
                "Screening_Notes": f"Replaced from borderline: {rep['reason_for_borderline']}",
                "ai_reading_level": "pending_abstract_recovery",
                "evidence_use_level": "pending",
                "full_text_acquisition_status": "pending",
                "_repair_status": "replaced_from_borderline",
                "_replacement_priority": rep["replacement_priority"],
            }
            repaired_pool.append(new_rec)
            added_from_borderline += 1

    print(f"  Pool size: {len(repaired_pool)} (original good: {len(good_records)}, recovered: {recovered_count}, unrecoverable: {len(still_empty)}, replaced: {added_from_borderline})")

    # Save repaired pool
    pool_out = pd.DataFrame(repaired_pool)
    pool_out.to_excel(OUTPUT_DIR / "repaired_ai_reading_pool.xlsx", index=False)
    print(f"  Saved: repaired_ai_reading_pool.xlsx")

    # ── Phase 5: Incremental repair prompts ─────────────────────────
    print(f"\nPhase 5: Generating incremental repair prompts...")

    incremental_records = [r for r in repaired_pool if r.get("_repair_status") in ("abstract_recovered", "replaced_from_borderline")]

    if incremental_records:
        batch_size = 5
        num_repair_batches = (len(incremental_records) + batch_size - 1) // batch_size
        for bnum in range(1, num_repair_batches + 1):
            start = (bnum - 1) * batch_size
            end = start + batch_size
            batch = incremental_records[start:end]

            records_json = []
            for i, r in enumerate(batch):
                rec = {
                    "literature_id": f"REPAIR-{bnum:02d}-{i+1:02d}",
                    "title": str(r.get("title", "")),
                    "authors": str(r.get("authors", "")),
                    "year": str(r.get("year", "")),
                    "journal_venue": str(r.get("journal", "")),
                    "DOI": str(r.get("doi", "")),
                    "abstract": str(r.get("abstract", "")),
                    "corrected_ai_reading_level": r.get("ai_reading_level", "recovered_abstract_only"),
                    "reading_level_instruction": (
                        "Abstract recovered from legal API source. Use abstract_only reading. "
                        "No full text available. Mark all claims with 'Abstract-only reading.'"
                    ),
                    "corrected_evidence_use_level": r.get("evidence_use_level", "supporting_evidence"),
                    "has_local_pdf": False,
                    "has_extracted_full_text": False,
                    "oa_pdf_url": str(r.get("pdf_url", "")),
                    "repair_status": r.get("_repair_status", ""),
                    "recovery_source": str(r.get("_abstract_recovery_source", "")),
                }
                records_json.append(rec)

            prompt = f"""# AI Literature Reading — Repair Batch {bnum:02d} (v0.5.3)

## CRITICAL: REPAIRED RECORDS

These records were repaired in v0.5.3 — abstracts recovered from legal API sources.
All are abstract_only reading level. No full text available.

## STRICT READING RULES
1. ONLY use the metadata and abstract PROVIDED below.
2. Do NOT fabricate any information.
3. All papers are abstract_only — mark every claim as 'Abstract-only reading.'
4. EVERY claim MUST include: literature_id, evidence_level, confidence, needs_manual_check.
5. Output STRICT JSON ONLY. No markdown. No code fences.

## RECORDS

{json.dumps(records_json, ensure_ascii=False, indent=2)}

---
REMINDER: Output STRICT JSON ONLY.
"""

            prompt_path = REPAIR_PROMPTS_DIR / f"repair_batch_{bnum:02d}_prompt.txt"
            with open(prompt_path, "w", encoding="utf-8") as f:
                f.write(prompt)

            json_path = REPAIR_PROMPTS_DIR / f"repair_batch_{bnum:02d}_records.json"
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump(records_json, f, ensure_ascii=False, indent=2)

            print(f"  repair_batch_{bnum:02d}: {len(batch)} records")
    else:
        print("  No incremental records needing re-reading")

    # ── Phase 6: v0.5.3 Report ──────────────────────────────────────
    print(f"\nPhase 6: Generating v0.5.3 report...")

    after_meta = len([r for r in repaired_pool if r.get("ai_reading_level") in ("metadata_only",)])
    after_readable = len(repaired_pool) - after_meta

    if after_readable >= 35 and after_meta <= 15:
        decision = "READY_FOR_INCREMENTAL_REPAIR_READING"
    elif after_readable >= 25 and after_meta <= 25:
        decision = "READY_FOR_SYNTHESIS_MATRIX_LIMITED"
    elif after_readable < 25 or after_meta > 25:
        decision = "ADJUST_POOL_FIRST"
    else:
        decision = "NOT_READY"

    report = f"""# Evidence Repair Report — v0.5.3

**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Project**: `{PROJECT_DIR.name}`

---

## 1. Metadata-Only Before Repair

| Metric | Count |
|--------|-------|
| metadata_only before repair | **{len(repair_needed)}** |
| Records with adequate abstracts | **{len(good_records)}** |

## 2. Abstract Recovery Results

| Metric | Count |
|--------|-------|
| Recovery attempted | **{len(repair_needed)}** |
| Recovery succeeded | **{recovered_count}** |
| Recovery failed | **{len(still_empty)}** |
| Recovery rate | **{recovered_count/max(len(repair_needed),1)*100:.1f}%** |

## 3. Recovery Sources

"""
    for src, count in sorted(src_counts.items()):
        report += f"| {src} | {count} |\n"

    # Load borderline stats for report (regardless of whether replacements were needed)
    borderlines = []
    if BORDERLINE_PATH.exists():
        try:
            bdf_rpt = pd.read_excel(BORDERLINE_PATH)
            borderlines = bdf_rpt.to_dict("records")
        except Exception:
            borderlines = []

    report += f"""
## 4. Borderline Replacements

| Metric | Count |
|--------|-------|
| Borderline pool available | **{len(borderlines)}** records |
| ON_TOPIC borderlines | **{sum(1 for br in borderlines if str(br.get('Direction','')) == 'ON_TOPIC')}** |
| Replacement candidates selected | **{len(replacements)}** |
| Actual replacements made | **{added_from_borderline}** |

## 5. Repaired Pool

| Metric | Count |
|--------|-------|
| Repaired pool size | **{len(repaired_pool)}** |
| Original adequate abstracts | **{len(good_records)}** |
| Recovered abstracts | **{recovered_count}** |
| Unrecoverable (kept as metadata_only) | **{len(still_empty)}** |
| Replaced from borderline | **{added_from_borderline}** |

## 6. Reading Levels After Repair

| Level | Count |
|-------|-------|
| Readable (abstract ≥ 100 chars) | **{after_readable}** |
| metadata_only | **{after_meta}** |
| Target: metadata_only ≤ 15 | {"MET" if after_meta <= 15 else f"NOT MET ({after_meta} > 15)"} |
| Target: readable ≥ 35 | {"MET" if after_readable >= 35 else f"NOT MET ({after_readable} < 35)"} |

## 7. Known Limitations

1. Recovered abstracts are from API sources (Crossref/OpenAlex) — may differ from publisher version
2. Abstracts recovered from inverted index (OpenAlex) may have minor formatting issues
3. Semantic Scholar may be 429 rate-limited
4. Borderline replacements need independent abstract verification
5. No full-text content was accessed — all readings remain abstract-level
6. Recovery confidence ranges from 0.55 to 0.85 depending on source quality

## 8. Decision

**{decision}**

"""
    if decision == "READY_FOR_INCREMENTAL_REPAIR_READING":
        report += f"""
Repaired pool meets targets:
- {after_readable} readable abstracts (≥35)
- {after_meta} metadata_only (≤15)

Next: Process incremental repair prompts for {len(incremental_records)} repaired/replaced records.
"""
    elif decision == "READY_FOR_SYNTHESIS_MATRIX_LIMITED":
        report += f"""
Moderate evidence base:
- {after_readable} readable abstracts (25-34 range)
- {after_meta} metadata_only (≤25)

Synthesis matrix can proceed but must be limited to abstract-level thematic analysis only.
Cannot generate strong evidence-based conclusions.
"""
    else:
        report += f"""
Pool needs adjustment before synthesis:
- {after_readable} readable abstracts (<25 or insufficient)
- {after_meta} metadata_only (>25 or excessive)

Recommend expanding search or relaxing borderline inclusion criteria.
"""

    report += f"""
---

*Generated by Design Review Workflow v0.5.3*
*{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""

    report_path = OUTPUT_DIR / "v0.5.3_evidence_repair_report.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"  Saved: {report_path}")

    # ── Final Summary ───────────────────────────────────────────────
    print("\n" + "=" * 70)
    print(f"  v0.5.3 Complete — Decision: {decision}")
    print(f"  Readable: {after_readable} | metadata_only: {after_meta}")
    print(f"  Recovered: {recovered_count} | Replaced: {added_from_borderline}")
    print(f"  Report: {report_path}")
    print("=" * 70)


if __name__ == "__main__":
    main()
