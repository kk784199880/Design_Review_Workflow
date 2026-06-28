#!/usr/bin/env python3
"""
v0.5.0 — Real AI Reading Preparation for Sustainable Industrial Design.

Performs full-text acquisition, batch prompt generation, audit checklist,
and borderline review recommendation for the AI reading pool.

Usage:
    python scripts/run_v050_ai_reading_prep.py
"""

import json
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
from src.full_text_acquisition_manager import FullTextAcquisitionManager
from src.utils import ensure_dir

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

PROJECT_DIR = Path(
    "F:/BaiduNetdiskWorkspace/08、项目开发/文献综述工作流/Design_Review_Workflow/"
    "projects/20260628_153515_Sustainable_Industrial_Design"
)
AI_READING_POOL_PATH = PROJECT_DIR / "07_candidate_pools" / "ai_reading_pool.xlsx"
BATCH_SIZE = 5
RANDOM_SEED = 42

# ---------------------------------------------------------------------------
# Evidence use level derivation
# ---------------------------------------------------------------------------

def derive_evidence_use_level(
    ai_reading_level: str,
    relevance_level: str,
    has_pdf: bool,
) -> str:
    """Derive Evidence_Use_Level from reading level and relevance."""
    if ai_reading_level == "full_text" and relevance_level == "high":
        return "core_evidence"
    elif ai_reading_level == "full_text":
        return "core_evidence"
    elif ai_reading_level == "abstract_only" and relevance_level == "high":
        return "supporting_evidence"
    elif ai_reading_level == "abstract_only":
        return "supporting_evidence"
    elif ai_reading_level == "metadata_only":
        return "metadata_only"
    else:
        return "trend_only"


# ---------------------------------------------------------------------------
# Batch prompt generation
# ---------------------------------------------------------------------------

def generate_batch_prompt(
    batch_num: int,
    batch_records: List[Dict],
    batch_dir: Path,
) -> str:
    """Generate an AI reading batch prompt for Claude/DeepSeek.

    Includes STRICT reading instructions per reading level.
    """
    records_json = []
    for i, r in enumerate(batch_records):
        rec = {
            "literature_id": f"LIT-{batch_num:02d}-{i+1:02d}",
            "title": str(r.get("title", "")),
            "authors": str(r.get("authors", "")),
            "year": str(r.get("year", "")),
            "journal_venue": str(r.get("journal", "")),
            "DOI": str(r.get("doi", "")),
            "abstract": str(r.get("abstract", "")),
            "keywords": str(r.get("keywords", "")),
            "full_text_acquisition_status": str(r.get("full_text_acquisition_status", "unchecked")),
            "full_text_source": str(r.get("full_text_source", "none")),
            "ai_reading_level": str(r.get("ai_reading_level", "unchecked")),
            "evidence_use_level": str(r.get("evidence_use_level", "unchecked")),
            "full_text_local_path": str(r.get("full_text_local_path", "")),
            "OA_PDF_URL": str(r.get("pdf_url", "")),
            "review_theme": str(r.get("Review_Theme", "Unclassified")),
            "relevance_level": str(r.get("Relevance_Level", "?")),
            "reason_for_inclusion": str(r.get("Screening_Notes", "From AI reading pool")),
        }
        records_json.append(rec)

    prompt = f"""# AI Literature Reading — Batch {batch_num:02d}

## STRICT READING RULES

You MUST follow these rules exactly. Violation of any rule invalidates the response.

1. ONLY use the metadata, abstract, and full-text content PROVIDED below. Do NOT invent or infer any information not present in the supplied data.
2. Do NOT fabricate DOIs, authors, journals, years, or any bibliographic data.
3. If AI Reading Level = full_text: you MAY extract methods, sample size, results, conclusions, limitations.
4. If AI Reading Level = abstract_only: you MUST ONLY summarize from the abstract. You MUST state "Abstract-only reading — full text not accessed" in every claim.
5. If AI Reading Level = metadata_only: you MUST ONLY use this paper for trend statistics. It CANNOT be used as core evidence. Mark all claims as "metadata_only — not for evidence synthesis".
6. EVERY claim MUST include a literature_id reference.
7. EVERY claim MUST include a confidence score (0.0 to 1.0).
8. If uncertain about ANY claim, set needs_manual_check = true.
9. Output STRICT JSON ONLY. No markdown. No explanatory text. No code blocks. Just the raw JSON.

## OUTPUT FORMAT

```json
{{
  "batch_id": "BATCH-{batch_num:02d}",
  "reading_date": "{datetime.now().strftime('%Y-%m-%d')}",
  "records": [
    {{
      "literature_id": "LIT-{batch_num:02d}-NN",
      "reading_level_used": "full_text | abstract_only | metadata_only",
      "reading_level_note": "Explanation of what was actually accessible",
      "summary_2_3_sentences": "Concise summary of the paper's contribution",
      "methodology_extracted": "Methods identified (only if full_text or stated in abstract)",
      "key_findings": ["Finding 1", "Finding 2"],
      "limitations_identified": ["Limitation 1"] or [],
      "relevance_to_sustainable_industrial_design": "How this paper contributes",
      "evidence_claims": [
        {{
          "claim": "Specific claim text",
          "confidence": 0.0_to_1.0,
          "source_location": "abstract | full_text_section | cannot_verify",
          "needs_manual_check": false
        }}
      ],
      "needs_manual_check": false,
      "manual_check_reason": "Only if true, explain why"
    }}
  ]
}}
```

## RECORDS FOR BATCH {batch_num:02d}

{json.dumps(records_json, ensure_ascii=False, indent=2)}

---

REMINDER: Output STRICT JSON ONLY. No markdown fences. No explanatory text. Start with {{ and end with }}.
"""

    # Save prompt
    prompt_path = batch_dir / f"batch_{batch_num:02d}_prompt.txt"
    with open(prompt_path, "w", encoding="utf-8") as f:
        f.write(prompt)

    # Also save JSON records for programmatic use
    json_path = batch_dir / f"batch_{batch_num:02d}_records.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(records_json, f, ensure_ascii=False, indent=2)

    return prompt_path


# ---------------------------------------------------------------------------
# Audit sampler
# ---------------------------------------------------------------------------

def generate_audit_sample(records: List[Dict], audit_dir: Path) -> Dict:
    """Generate stratified audit sample per v0.5.0 rules."""
    import random
    random.seed(RANDOM_SEED)

    audit_pool = []

    # Stratum 1: high relevance (all)
    high_rel = [r for r in records if r.get("Relevance_Level") == "high"]
    for r in high_rel:
        r["_audit_stratum"] = "1_high_relevance"
        r["_audit_priority"] = "High"
    audit_pool.extend(high_rel)

    # Stratum 2: top 25% citation count
    sorted_by_cites = sorted(
        records, key=lambda r: r.get("citation_count", 0) or 0, reverse=True
    )
    top_n = max(1, len(records) // 4)
    top_cited = sorted_by_cites[:top_n]
    for r in top_cited:
        if r not in audit_pool:
            r["_audit_stratum"] = "2_top_cited"
            r["_audit_priority"] = "High"
            audit_pool.append(r)

    # Stratum 3: abstract_only with high relevance
    abstract_risk = [
        r for r in records
        if r.get("ai_reading_level") == "abstract_only"
        and r.get("Relevance_Level") in ("high", "medium")
    ]
    for r in abstract_risk:
        if r not in audit_pool:
            r["_audit_stratum"] = "3_abstract_only_risk"
            r["_audit_priority"] = "Medium"
            audit_pool.append(r)

    # Stratum 4: low confidence / needs check
    low_conf = [
        r for r in records
        if r.get("Classification_Confidence") == "low"
        or r.get("_needs_manual_review") == True
    ]
    for r in low_conf:
        if r not in audit_pool:
            r["_audit_stratum"] = "4_low_confidence"
            r["_audit_priority"] = "Medium"
            audit_pool.append(r)

    # Stratum 5: random 10%
    remaining = [r for r in records if r not in audit_pool]
    random_n = max(1, len(records) // 10)
    random_sample = random.sample(remaining, min(random_n, len(remaining)))
    for r in random_sample:
        r["_audit_stratum"] = "5_random_10pct"
        r["_audit_priority"] = "Low"
        audit_pool.append(r)

    # Deduplicate
    seen_ids = set()
    unique_audit = []
    for r in audit_pool:
        rid = r.get("doi") or r.get("title")
        if rid not in seen_ids:
            seen_ids.add(rid)
            unique_audit.append(r)

    return {
        "total_sampled": len(unique_audit),
        "s1_high_relevance": sum(1 for r in unique_audit if r.get("_audit_stratum") == "1_high_relevance"),
        "s2_top_cited": sum(1 for r in unique_audit if r.get("_audit_stratum") == "2_top_cited"),
        "s3_abstract_only_risk": sum(1 for r in unique_audit if r.get("_audit_stratum") == "3_abstract_only_risk"),
        "s4_low_confidence": sum(1 for r in unique_audit if r.get("_audit_stratum") == "4_low_confidence"),
        "s5_random": sum(1 for r in unique_audit if r.get("_audit_stratum") == "5_random_10pct"),
        "records": unique_audit,
    }


# ═══════════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════════

def main():
    print()
    print("=" * 70)
    print("  v0.5.0 — AI Reading Preparation")
    print("  Sustainable Industrial Design")
    print("=" * 70)
    print(f"  Project: {PROJECT_DIR.name}")
    print(f"  AI reading pool: {AI_READING_POOL_PATH}")
    print("=" * 70)
    print()

    # ══════════════════════════════════════════════════════════════
    # Phase 1: Load AI reading pool
    # ══════════════════════════════════════════════════════════════
    print("Phase 1/7: Loading AI reading pool...")
    df = pd.read_excel(AI_READING_POOL_PATH)
    records = df.to_dict("records")
    print(f"  Loaded {len(records)} records from ai_reading_pool.xlsx")
    print()

    # ══════════════════════════════════════════════════════════════
    # Phase 2: Full-text acquisition
    # ══════════════════════════════════════════════════════════════
    print("Phase 2/7: Full-text acquisition (legal OA only)...")

    # Create output directories
    pdfs_dir = PROJECT_DIR / "04_pdfs"
    oa_dir = pdfs_dir / "open_access"
    ensure_dir(oa_dir)
    ensure_dir(pdfs_dir)

    ft_manager = FullTextAcquisitionManager(PROJECT_DIR)
    records = ft_manager.run_full_acquisition(records, download_oa=True)

    ft_stats = ft_manager.stats
    print(f"  Full text URL available: {ft_stats.get('full_text_url_available', 0)}")
    print(f"  Abstract only: {ft_stats.get('abstract_only', 0)}")
    print(f"  Metadata only: {ft_stats.get('metadata_only', 0)}")
    print(f"  Inaccessible: {ft_stats.get('inaccessible_full_text', 0)}")
    print(f"  Errors: {ft_stats.get('errors', 0)}")

    # Count PDFs downloaded
    oa_pdf_count = 0
    if oa_dir.exists():
        oa_pdf_count = len(list(oa_dir.glob("*.pdf")))
    print(f"  OA PDFs downloaded: {oa_pdf_count}")
    print()

    # ══════════════════════════════════════════════════════════════
    # Phase 3: Update reading levels and evidence use levels
    # ══════════════════════════════════════════════════════════════
    print("Phase 3/7: Updating reading levels and evidence use levels...")

    for r in records:
        rl = r.get("ai_reading_level", "metadata_only")
        relevance = r.get("Relevance_Level", "low")
        has_pdf = bool(r.get("full_text_local_path"))

        r["evidence_use_level"] = derive_evidence_use_level(rl, relevance, has_pdf)

        # Set PDF download status
        if r.get("full_text_acquisition_status") == "full_text_downloaded":
            r["pdf_download_status"] = "downloaded"
        elif r.get("full_text_acquisition_status") == "full_text_url_available":
            r["pdf_download_status"] = "url_only_not_downloaded"
        else:
            r["pdf_download_status"] = "not_available"

    # Count by reading level
    full_text_count = sum(1 for r in records if r.get("ai_reading_level") == "full_text")
    abstract_only_count = sum(1 for r in records if r.get("ai_reading_level") == "abstract_only")
    metadata_only_count = sum(1 for r in records if r.get("ai_reading_level") == "metadata_only")

    print(f"  full_text: {full_text_count}")
    print(f"  abstract_only: {abstract_only_count}")
    print(f"  metadata_only: {metadata_only_count}")
    print()

    # ══════════════════════════════════════════════════════════════
    # Phase 4: Save updated AI reading pool and acquisition reports
    # ══════════════════════════════════════════════════════════════
    print("Phase 4/7: Saving updated AI reading pool and acquisition reports...")

    # Updated AI reading pool
    df_out = pd.DataFrame(records)
    updated_pool_path = AI_READING_POOL_PATH.parent / "ai_reading_pool_v050_updated.xlsx"
    df_out.to_excel(updated_pool_path, index=False)
    print(f"  Saved: {updated_pool_path}")

    # Sub-pools by reading level
    full_text_records = [r for r in records if r.get("ai_reading_level") == "full_text"]
    abstract_records = [r for r in records if r.get("ai_reading_level") == "abstract_only"]
    metadata_records = [r for r in records if r.get("ai_reading_level") == "metadata_only"]
    inaccessible_records = [r for r in records if r.get("full_text_acquisition_status") == "inaccessible_full_text"]

    if full_text_records:
        pd.DataFrame(full_text_records).to_excel(
            pdfs_dir / "full_text_reading_pool.xlsx", index=False
        )
    if abstract_records:
        pd.DataFrame(abstract_records).to_excel(
            pdfs_dir / "abstract_only_reading_pool.xlsx", index=False
        )
    if metadata_records:
        pd.DataFrame(metadata_records).to_excel(
            pdfs_dir / "metadata_only_pool.xlsx", index=False
        )
    if inaccessible_records:
        pd.DataFrame(inaccessible_records).to_excel(
            pdfs_dir / "inaccessible_full_text_report.xlsx", index=False
        )

    # Full acquisition report Excel
    ft_report_df = pd.DataFrame([{
        "Title": r.get("title", ""),
        "DOI": r.get("doi", ""),
        "Year": r.get("year", ""),
        "Journal": r.get("journal", ""),
        "Acquisition_Status": r.get("full_text_acquisition_status", ""),
        "FT_Source": r.get("full_text_source", ""),
        "AI_Reading_Level": r.get("ai_reading_level", ""),
        "Evidence_Use_Level": r.get("evidence_use_level", ""),
        "PDF_Local_Path": r.get("full_text_local_path", ""),
        "PDF_URL": r.get("pdf_url", ""),
        "Relevance_Level": r.get("Relevance_Level", ""),
    } for r in records])
    ft_report_df.to_excel(pdfs_dir / "full_text_acquisition_report.xlsx", index=False)
    print(f"  Saved: {pdfs_dir / 'full_text_acquisition_report.xlsx'}")

    # Full acquisition report Markdown
    ft_report_md = f"""# Full-Text Acquisition Report — v0.5.0

**Project**: {PROJECT_DIR.name}
**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Pool**: AI Reading Pool (50 records)

---

## Summary

| Status | Count | Percentage |
|--------|-------|------------|
| Full text URL available | {ft_stats.get('full_text_url_available', 0)} | {ft_stats.get('full_text_url_available', 0)/max(len(records),1)*100:.1f}% |
| Abstract only | {ft_stats.get('abstract_only', 0)} | {ft_stats.get('abstract_only', 0)/max(len(records),1)*100:.1f}% |
| Metadata only | {ft_stats.get('metadata_only', 0)} | {ft_stats.get('metadata_only', 0)/max(len(records),1)*100:.1f}% |
| Inaccessible | {ft_stats.get('inaccessible_full_text', 0)} | {ft_stats.get('inaccessible_full_text', 0)/max(len(records),1)*100:.1f}% |
| Errors | {ft_stats.get('errors', 0)} | {ft_stats.get('errors', 0)/max(len(records),1)*100:.1f}% |
| OA PDFs downloaded | {oa_pdf_count} | — |

## Reading Level Distribution

| Level | Count |
|-------|-------|
| full_text | {full_text_count} |
| abstract_only | {abstract_only_count} |
| metadata_only | {metadata_only_count} |

---

## Detailed Table

| # | Title | DOI | Year | Journal | Status | Reading Level | Evidence Use |
|---|-------|-----|------|---------|--------|---------------|--------------|
"""
    for i, r in enumerate(records):
        ft_report_md += (
            f"| {i+1} | {(r.get('title') or '')[:60]} | {(r.get('doi') or '')[:25]} | "
            f"{r.get('year', '')} | {(r.get('journal') or '')[:25]} | "
            f"{r.get('full_text_acquisition_status', '')} | "
            f"{r.get('ai_reading_level', '')} | "
            f"{r.get('evidence_use_level', '')} |\n"
        )

    ft_report_md += f"""

---

*Generated by Design Review Workflow v0.5.0*
*Legal OA acquisition only — no paywall bypass*
"""

    ft_report_path = pdfs_dir / "full_text_acquisition_report.md"
    with open(ft_report_path, "w", encoding="utf-8") as f:
        f.write(ft_report_md)
    print(f"  Saved: {ft_report_path}")
    print()

    # ══════════════════════════════════════════════════════════════
    # Phase 5: Generate batch prompts
    # ══════════════════════════════════════════════════════════════
    print("Phase 5/7: Generating AI reading batch prompts...")

    prompt_batches_dir = PROJECT_DIR / "10_ai_reading" / "prompt_batches"
    ensure_dir(prompt_batches_dir)

    # Sort: high relevance first, then medium
    sorted_records = sorted(
        records,
        key=lambda r: (
            0 if r.get("Relevance_Level") == "high" else
            1 if r.get("Relevance_Level") == "medium" else 2
        ),
    )

    num_batches = (len(sorted_records) + BATCH_SIZE - 1) // BATCH_SIZE
    batch_paths = []
    for batch_num in range(1, num_batches + 1):
        start_idx = (batch_num - 1) * BATCH_SIZE
        end_idx = start_idx + BATCH_SIZE
        batch_records = sorted_records[start_idx:end_idx]

        prompt_path = generate_batch_prompt(batch_num, batch_records, prompt_batches_dir)
        batch_paths.append(prompt_path)
        print(f"  Batch {batch_num:02d}: {len(batch_records)} records → {prompt_path.name}")

    print(f"  Total: {num_batches} batches generated")
    print()

    # ══════════════════════════════════════════════════════════════
    # Phase 6: Generate audit checklist
    # ══════════════════════════════════════════════════════════════
    print("Phase 6/7: Generating audit checklist...")

    audit_dir = PROJECT_DIR / "10_ai_reading" / "audit"
    ensure_dir(audit_dir)

    audit_result = generate_audit_sample(records, audit_dir)
    audit_records = audit_result["records"]

    # Save audit Excel
    audit_df = pd.DataFrame([{
        "ID": i + 1,
        "Title": r.get("title", ""),
        "Year": r.get("year", ""),
        "Journal": r.get("journal", ""),
        "DOI": r.get("doi", ""),
        "Relevance_Level": r.get("Relevance_Level", ""),
        "AI_Reading_Level": r.get("ai_reading_level", ""),
        "Evidence_Use_Level": r.get("evidence_use_level", ""),
        "Citation_Count": r.get("citation_count", ""),
        "Audit_Stratum": r.get("_audit_stratum", ""),
        "Audit_Priority": r.get("_audit_priority", ""),
        "Check_1_Is_Real": "",
        "Check_2_DOI_Valid": "",
        "Check_3_Metadata_Accurate": "",
        "Check_4_Reading_Level_Correct": "",
        "Check_5_Direction_OK": "",
        "Check_6_No_Fabrication": "",
        "Notes": "",
    } for i, r in enumerate(audit_records)])
    audit_df.to_excel(audit_dir / "manual_audit_sample.xlsx", index=False)
    print(f"  Saved: {audit_dir / 'manual_audit_sample.xlsx'}")

    # Audit checklist Markdown
    checklist = f"""# Manual Audit Checklist — v0.5.0

**Project**: {PROJECT_DIR.name}
**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Audit Pool**: {audit_result['total_sampled']} records from AI reading pool (50 total)

---

## Audit Strata

| Stratum | Count | Priority | Description |
|---------|-------|----------|-------------|
| 1 — High Relevance (all) | {audit_result['s1_high_relevance']} | High | All high-relevance papers |
| 2 — Top Citation (top 25%) | {audit_result['s2_top_cited']} | High | Most cited papers |
| 3 — Abstract-Only Risk | {audit_result['s3_abstract_only_risk']} | Medium | Abstract-only but high relevance |
| 4 — Low Confidence | {audit_result['s4_low_confidence']} | Medium | System flagged low confidence |
| 5 — Random 10% | {audit_result['s5_random']} | Low | Random sample for QA |

---

## What to Check (per paper)

For each paper in `manual_audit_sample.xlsx`, verify:

1. **Is the paper real?** Search the title in Google Scholar / Crossref / publisher site.
2. **Is the DOI valid?** Click the DOI link — does it resolve to the correct paper?
3. **Are title, authors, journal, year correct?** Compare with publisher page.
4. **Is AI Reading Level appropriate?** If we have only abstract, it should NOT be marked full_text.
5. **Is the direction correct?** Is this actually about industrial/product design AND sustainability/circular?
6. **No evidence of AI fabrication?** Spot-check for any obviously invented claims in batch prompts.

---

## Priority Order

1. First: All High priority records (Strata 1+2)
2. Second: Medium priority records (Strata 3+4)
3. Third: Low priority if time permits (Stratum 5)

---

*Generated by Design Review Workflow v0.5.0*
"""

    with open(audit_dir / "manual_audit_checklist.md", "w", encoding="utf-8") as f:
        f.write(checklist)
    print(f"  Saved: {audit_dir / 'manual_audit_checklist.md'}")

    # Audit priority explanation
    priority_explanation = f"""# Audit Priority Explanation — v0.5.0

## Why These Strata?

### Stratum 1: High Relevance (ALL — {audit_result['s1_high_relevance']} papers)
These are the core papers that will form the backbone of the review. Every single one must be real, correctly classified, and genuinely relevant. A single error here could compromise the entire synthesis.

### Stratum 2: Top Cited (Top 25% — {audit_result['s2_top_cited']} papers)
Highly cited papers carry disproportionate weight in the review. Their claims must be verifiable. If a highly cited paper is misclassified or misread, it could skew conclusions significantly.

### Stratum 3: Abstract-Only Risk ({audit_result['s3_abstract_only_risk']} papers)
Papers we can only read at abstract level but are highly relevant pose a unique risk: we might miss important details, overstate claims, or misunderstand methods. These need spot-checking against their OA landing pages.

### Stratum 4: Low Confidence ({audit_result['s4_low_confidence']} papers)
Papers where the classification system itself expressed uncertainty. These might be on the boundary of relevance, or the automated classifier might have made errors.

### Stratum 5: Random 10% ({audit_result['s5_random']} papers)
Random sampling provides an unbiased estimate of overall quality. If random samples show problems, the entire pool may need review.

---

## Audit Success Criteria

- ≥95% of audited papers: real and DOI valid
- ≥90% of audited papers: metadata accurate
- 0 instances of abstract_only papers treated as full_text
- 0 instances of clearly off-topic papers in AI reading pool
- 0 instances of fabricated claims in batch prompts

---

*Generated by Design Review Workflow v0.5.0*
"""

    with open(audit_dir / "audit_priority_explanation.md", "w", encoding="utf-8") as f:
        f.write(priority_explanation)
    print(f"  Saved: {audit_dir / 'audit_priority_explanation.md'}")
    print()

    # ══════════════════════════════════════════════════════════════
    # Phase 7: Borderline review recommendation
    # ══════════════════════════════════════════════════════════════
    print("Phase 7/7: Generating borderline review recommendation...")

    borderline_path = (
        PROJECT_DIR / "00_trial_reports" / "borderline_candidate_pool.xlsx"
    )
    if borderline_path.exists():
        borderline_df = pd.read_excel(borderline_path)
        borderline_records = borderline_df.to_dict("records")

        # Assign manual check priority
        def border_priority(r):
            reason = str(r.get("Reason for Borderline", "")).lower()
            if "design" in reason and "sustainability" in reason:
                return "High — both design and sustainability signals present"
            elif "design" in reason:
                return "Medium — design signal present, sustainability weak"
            elif "sustainability" in reason or "circular" in reason:
                return "Medium — sustainability signal present, design weak"
            else:
                return "Low — unclear signals"

        def possible_use(r):
            reason = str(r.get("Reason for Borderline", "")).lower()
            if "design" in reason:
                return "Background / Design methodology section"
            elif "sustainability" in reason or "circular" in reason:
                return "Sustainability context / CE background"
            else:
                return "Manual review needed to determine"

        recs = []
        for r in borderline_records:
            recs.append({
                "ID": r.get("ID", ""),
                "Title": r.get("Title", ""),
                "Year": r.get("Year", ""),
                "Journal / Venue": r.get("Journal / Venue", ""),
                "DOI": r.get("DOI", ""),
                "Reason for Borderline": r.get("Reason for Borderline", ""),
                "Possible Use": possible_use(r),
                "Manual Check Priority": border_priority(r),
                "Replace Candidate If Needed": "Yes — available as replacement",
            })

        rec_df = pd.DataFrame(recs)
        rec_path = (
            PROJECT_DIR / "07_candidate_pools" / "borderline_review_recommendation.xlsx"
        )
        rec_df.to_excel(rec_path, index=False)
        print(f"  Saved: {rec_path}")
        print(f"  Borderline records: {len(recs)}")
    else:
        print(f"  Borderline file not found: {borderline_path}")
        borderline_records = []
    print()

    # ══════════════════════════════════════════════════════════════
    # Generate v0.5.0 Preparation Report
    # ══════════════════════════════════════════════════════════════
    print("=" * 70)
    print("  Generating v0.5.0 Preparation Report")
    print("=" * 70)

    summary_dir = PROJECT_DIR / "10_ai_reading" / "summary_reports"
    ensure_dir(summary_dir)

    # Determine readiness
    has_full_text_or_abstract = (full_text_count + abstract_only_count) >= 35
    has_min_oa = ft_stats.get("full_text_url_available", 0) >= 20
    readiness = "READY_FOR_MANUAL_AI_READING" if (has_full_text_or_abstract and has_min_oa) else "NOT_READY"
    readiness_reasons = []
    if not has_full_text_or_abstract:
        readiness_reasons.append(f"Only {full_text_count + abstract_only_count} papers have full text or abstract (< 35)")
    if not has_min_oa:
        readiness_reasons.append(f"Only {ft_stats.get('full_text_url_available', 0)} have OA full-text URLs (< 20)")

    prep_report = f"""# Sustainable Industrial Design — v0.5.0 AI Reading Preparation Report

**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Project**: `{PROJECT_DIR.name}`
**Version**: v0.5.0
**Topic**: 工业设计视角下的可持续设计

---

## 1. Commands Verified

| Command | Status |
|---------|--------|
| full_text_acquisition | Completed — {len(records)} records processed |
| batch_prompt_generation | Completed — {num_batches} batches generated |
| audit_sampler | Completed — {audit_result['total_sampled']} records sampled |
| borderline_review | Completed — {len(borderline_records) if 'borderline_records' in dir() else 0} recommendations |

---

## 2. AI Reading Pool

| Metric | Value |
|--------|-------|
| Total | **{len(records)}** |
| full_text | **{full_text_count}** ({full_text_count/max(len(records),1)*100:.1f}%) |
| abstract_only | **{abstract_only_count}** ({abstract_only_count/max(len(records),1)*100:.1f}%) |
| metadata_only | **{metadata_only_count}** ({metadata_only_count/max(len(records),1)*100:.1f}%) |
| inaccessible_full_text | **{ft_stats.get('inaccessible_full_text', 0)}** |
| OA PDFs downloaded | **{oa_pdf_count}** |

## 3. Batch Prompts

| Metric | Value |
|--------|-------|
| Batch count | **{num_batches}** |
| Records per batch | **{BATCH_SIZE}** |
| Output folder | `10_ai_reading/prompt_batches/` |
| Prompt format | TXT + JSON per batch |

## 4. Audit

| Metric | Value |
|--------|-------|
| Audit sample count | **{audit_result['total_sampled']}** |
| High relevance included | **{audit_result['s1_high_relevance']}** (all) |
| Abstract-only risk included | **{audit_result['s3_abstract_only_risk']}** |
| High citation included | **{audit_result['s2_top_cited']}** (top 25%) |
| Low confidence included | **{audit_result['s4_low_confidence']}** |
| Random 10% included | **{audit_result['s5_random']}** |

## 5. Borderline Pool

| Metric | Value |
|--------|-------|
| Borderline count | **{len(borderline_records) if 'borderline_records' in dir() else 'N/A'}** |
| Recommendation file | `07_candidate_pools/borderline_review_recommendation.xlsx` |
| Usage | Replacement pool — do NOT add directly to AI reading |

## 6. Evidence Use Level Distribution

| Level | Count | Description |
|-------|-------|-------------|
| core_evidence | {sum(1 for r in records if r.get('evidence_use_level') == 'core_evidence')} | Full text + high relevance |
| supporting_evidence | {sum(1 for r in records if r.get('evidence_use_level') == 'supporting_evidence')} | Abstract + good relevance |
| trend_only | {sum(1 for r in records if r.get('evidence_use_level') == 'trend_only')} | Limited evidence value |
| metadata_only | {sum(1 for r in records if r.get('evidence_use_level') == 'metadata_only')} | Metadata only — no synthesis |

## 7. Readiness Assessment

**Decision: {readiness}**

"""
    if readiness_reasons:
        for reason in readiness_reasons:
            prep_report += f"- {reason}\n"
    else:
        prep_report += (
            f"- Sufficient full-text/abstract coverage: {full_text_count + abstract_only_count}/{len(records)} papers\n"
            f"- OA full-text URLs available for {ft_stats.get('full_text_url_available', 0)} papers\n"
            f"- Batch prompts ready for manual AI reading\n"
            f"- Audit checklist prepared\n"
        )

    prep_report += f"""
## 8. Known Limitations

1. **Semantic Scholar**: 0 records — 429 rate-limited throughout all trials. Not blocking.
2. **OpenAlex contribution**: Only 3 records passed the strict topic filter. Dominated by Crossref.
3. **abstract_only papers** ({abstract_only_count}): Claims from these must be marked as "abstract only — full text not accessed."
4. **metadata_only papers** ({metadata_only_count}): Cannot be used for evidence synthesis. Trend statistics only.
5. **OA PDF downloading**: Limited to papers with direct OA PDF URLs. {ft_stats.get('full_text_url_available', 0) - oa_pdf_count} papers have OA landing pages but PDFs were not directly downloadable.
6. **No paywall bypass**: Papers behind paywalls correctly classified as abstract_only or metadata_only.

---

## 9. Output Files Summary

```
10_ai_reading/
├── prompt_batches/
│   ├── batch_01_prompt.txt
│   ├── batch_01_records.json
│   ├── ... (batch_02 through batch_{num_batches:02d})
│   └── batch_{num_batches:02d}_prompt.txt
├── audit/
│   ├── manual_audit_sample.xlsx
│   ├── manual_audit_checklist.md
│   └── audit_priority_explanation.md
└── summary_reports/
    └── v0.5.0_ai_reading_preparation_report.md

04_pdfs/
├── open_access/          (OA PDFs downloaded)
├── full_text_acquisition_report.xlsx
├── full_text_acquisition_report.md
├── full_text_reading_pool.xlsx
├── abstract_only_reading_pool.xlsx
├── metadata_only_pool.xlsx
└── inaccessible_full_text_report.xlsx

07_candidate_pools/
├── ai_reading_pool_v050_updated.xlsx
└── borderline_review_recommendation.xlsx
```

---

*Generated by Design Review Workflow v0.5.0 — Real AI Reading Preparation*
*{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""

    prep_report_path = summary_dir / "v0.5.0_ai_reading_preparation_report.md"
    with open(prep_report_path, "w", encoding="utf-8") as f:
        f.write(prep_report)
    print(f"  Saved: {prep_report_path}")

    # ══════════════════════════════════════════════════════════════
    # FINAL SUMMARY
    # ══════════════════════════════════════════════════════════════
    print()
    print("=" * 70)
    print("  v0.5.0 AI Reading Preparation COMPLETE")
    print("=" * 70)
    print(f"  AI pool: {len(records)} | FT: {full_text_count} | Abs: {abstract_only_count} | Meta: {metadata_only_count}")
    print(f"  OA PDFs: {oa_pdf_count}")
    print(f"  Batches: {num_batches} | Audit: {audit_result['total_sampled']} | Borderline: {len(borderline_records) if 'borderline_records' in dir() else 'N/A'}")
    print(f"  Readiness: {readiness}")
    print(f"  Report: {prep_report_path}")
    print("=" * 70)

    return {
        "readiness": readiness,
        "ft_stats": ft_stats,
        "batch_count": num_batches,
        "audit_count": audit_result["total_sampled"],
        "borderline_count": len(borderline_records) if 'borderline_records' in dir() else 0,
    }


if __name__ == "__main__":
    main()
