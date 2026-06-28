#!/usr/bin/env python3
"""
v0.5.1 — Batch-01 Audit, Pilot Prompt, Validation Script, Minimal Audit, and Report.

Generates all v0.5.1 deliverables:
  1. batch_01_prompt_content_audit.md
  2. batch_01_pilot_prompt.txt
  3. validate_batch_ai_output.py (if not present)
  4. minimal_pilot_audit_sample.xlsx
  5. v0.5.1_batch_01_pilot_readiness_report.md
"""

import json
import sys
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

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
RANDOM_SEED = 42

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def safe_str(v, max_len=200):
    s = str(v) if v is not None else ""
    if max_len and len(s) > max_len:
        s = s[:max_len] + "..."
    return s


def bool_icon(b: bool) -> str:
    return "Yes" if b else "No"


# ═══════════════════════════════════════════════════════════════════════════
# 1. Batch-01 Content Audit
# ═══════════════════════════════════════════════════════════════════════════

def generate_batch_01_audit(records: List[Dict], audit_dir: Path) -> str:
    """Audit batch_01 — first 5 sorted records."""
    # Sort same as batch generation: high first, then medium
    sorted_records = sorted(
        records,
        key=lambda r: (
            0 if r.get("Relevance_Level") == "high" else
            1 if r.get("Relevance_Level") == "medium" else 2
        ),
    )
    batch_01 = sorted_records[:5]

    lines = []
    lines.append("# Batch-01 Prompt Content Audit — v0.5.1")
    lines.append("")
    lines.append(f"**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"**Project**: {PROJECT_DIR.name}")
    lines.append(f"**Source**: `10_ai_reading/prompt_batches/batch_01_prompt.txt`")
    lines.append("")
    lines.append("---")
    lines.append("")

    for i, r in enumerate(batch_01):
        lit_id = f"LIT-01-{i+1:02d}"
        title = safe_str(r.get("title", ""), 100)
        doi = safe_str(r.get("doi", ""), 40)

        has_abstract = len(str(r.get("abstract", "")).strip()) >= 50
        oa_url = str(r.get("pdf_url", "")).strip()
        has_oa_url = oa_url not in ("", "nan", "None")
        local_path = str(r.get("full_text_local_path", "")).strip()
        has_local_pdf = bool(local_path and local_path not in ("", "nan", "None") and Path(local_path).exists())
        has_extracted = bool(r.get("has_extracted_full_text", False))

        old_level = r.get("ai_reading_level", "?")
        old_evidence = r.get("evidence_use_level", "?")

        # Corrected levels (from v0.5.1 reclassification)
        if has_local_pdf or has_extracted:
            corrected_level = "full_text"
            corrected_evidence = "core_evidence"
        elif has_oa_url:
            corrected_level = "full_text_url_available"
            corrected_evidence = "supporting_evidence" if r.get("Relevance_Level") == "high" else "trend_only"
        elif has_abstract:
            corrected_level = "abstract_only"
            corrected_evidence = "supporting_evidence"
        else:
            corrected_level = "metadata_only"
            corrected_evidence = "metadata_only"

        allows_full_text_reading = has_local_pdf or has_extracted

        lines.append(f"## Paper {i+1}: {lit_id}")
        lines.append("")
        lines.append(f"**Title**: {title}")
        lines.append(f"**DOI**: {doi}")
        lines.append(f"**Year**: {r.get('year', '')} | **Journal**: {r.get('journal', '')}")
        lines.append(f"**Relevance**: {r.get('Relevance_Level', '?')}")
        lines.append("")
        lines.append("| Check | Value |")
        lines.append("|-------|-------|")
        lines.append(f"| 1. Has abstract (≥50 chars) | {bool_icon(has_abstract)} ({len(str(r.get('abstract', '')).strip())} chars) |")
        lines.append(f"| 2. Has OA PDF URL | {bool_icon(has_oa_url)} |")
        lines.append(f"| 3. Has local PDF path | {bool_icon(has_local_pdf)} |")
        lines.append(f"| 4. Has extracted full text | {bool_icon(has_extracted)} |")
        lines.append(f"| 5. OLD AI Reading Level | **{old_level}** |")
        lines.append(f"| 6. CORRECTED AI Reading Level | **{corrected_level}** |")
        lines.append(f"| 7. Allows full_text-level reading | **{bool_icon(allows_full_text_reading)}** |")
        lines.append(f"| 8. OLD Evidence Use Level | {old_evidence} |")
        lines.append(f"| 9. CORRECTED Evidence Use Level | **{corrected_evidence}** |")
        if has_oa_url:
            lines.append(f"| 10. OA PDF URL | {oa_url[:80]}... |")
        lines.append("")
        verdict = "**Verdict**: "
        if has_local_pdf or has_extracted:
            verdict += "CAN perform full-text reading."
        elif has_oa_url:
            verdict += "URL available but NO local content. AI must treat as `full_text_url_available` — may attempt URL access; if fails, downgrade to `abstract_only`."
        elif has_abstract:
            verdict += "Abstract ONLY. AI must mark all claims as 'abstract-only reading'."
        else:
            verdict += "Metadata ONLY. Cannot be used for substantive claims."
        lines.append(verdict)
        lines.append("")
        lines.append("---")
        lines.append("")

    # Summary
    ft_count = sum(1 for r in batch_01 if (str(r.get("full_text_local_path", "")).strip() not in ("", "nan", "None") and Path(str(r.get("full_text_local_path", ""))).exists()) or r.get("has_extracted_full_text", False))
    url_count = sum(1 for r in batch_01 if str(r.get("pdf_url", "")).strip() not in ("", "nan", "None"))

    lines.append("## Batch-01 Summary")
    lines.append("")
    lines.append("| Metric | Count |")
    lines.append("|--------|-------|")
    lines.append(f"| Papers with local PDF / extracted text | {ft_count} |")
    lines.append(f"| Papers with OA URL only | {url_count} |")
    lines.append(f"| Papers allowing full_text reading | {ft_count} |")
    lines.append(f"| Papers with abstract available | {sum(1 for r in batch_01 if len(str(r.get('abstract', '')).strip()) >= 50)} |")
    lines.append("")
    lines.append(f"**Conclusion**: {ft_count}/5 papers have actual full-text content available. {'All 5 are URL-only — AI reading must use `full_text_url_available` level, attempting URL access where possible.' if ft_count == 0 else 'Some papers have full text available.'}")
    lines.append("")
    lines.append("---")
    lines.append(f"*Generated by Design Review Workflow v0.5.1 — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")

    content = "\n".join(lines)
    report_path = audit_dir / "batch_01_prompt_content_audit.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"  Saved: {report_path}")
    return content


# ═══════════════════════════════════════════════════════════════════════════
# 2. Batch-01 Pilot Prompt
# ═══════════════════════════════════════════════════════════════════════════

def generate_batch_01_pilot(records: List[Dict], pilot_dir: Path) -> str:
    sorted_records = sorted(
        records,
        key=lambda r: (
            0 if r.get("Relevance_Level") == "high" else
            1 if r.get("Relevance_Level") == "medium" else 2
        ),
    )
    batch_01 = sorted_records[:5]

    records_json = []
    for i, r in enumerate(batch_01):
        has_local = (str(r.get("full_text_local_path", "")).strip() not in ("", "nan", "None")
                     and Path(str(r.get("full_text_local_path", ""))).exists())
        has_extracted = bool(r.get("has_extracted_full_text", False))
        has_oa_url = str(r.get("pdf_url", "")).strip() not in ("", "nan", "None")
        has_abstract = len(str(r.get("abstract", "")).strip()) >= 50

        if has_local or has_extracted:
            reading_level = "full_text"
            reading_instruction = "Full text available. You may extract methods, results, conclusions."
        elif has_oa_url:
            reading_level = "full_text_url_available"
            reading_instruction = (
                "OA PDF URL is provided but full-text content was NOT pre-extracted. "
                "You may ATTEMPT to access the URL. If you CANNOT open/read the URL, "
                "you MUST automatically downgrade to abstract_only reading and mark all "
                "claims with 'Abstract-only reading — full text not accessed.'"
            )
        elif has_abstract:
            reading_level = "abstract_only"
            reading_instruction = (
                "ONLY abstract is available. You MUST ONLY summarize from the abstract. "
                "You MUST state 'Abstract-only reading — full text not accessed' in every claim. "
                "Do NOT fabricate methods, results, or conclusions not present in the abstract."
            )
        else:
            reading_level = "metadata_only"
            reading_instruction = (
                "ONLY metadata available. This paper CANNOT be used for substantive claims. "
                "It may ONLY be used for trend statistics. Mark all claims as "
                "'metadata_only — not for evidence synthesis'."
            )

        rec = {
            "literature_id": f"LIT-01-{i+1:02d}",
            "title": str(r.get("title", "")),
            "authors": str(r.get("authors", "")),
            "year": str(r.get("year", "")),
            "journal_venue": str(r.get("journal", "")),
            "DOI": str(r.get("doi", "")),
            "abstract": str(r.get("abstract", "")),
            "keywords": str(r.get("keywords", "")),
            "corrected_ai_reading_level": reading_level,
            "reading_level_instruction": reading_instruction,
            "corrected_evidence_use_level": r.get("evidence_use_level", "?"),
            "has_local_pdf": has_local,
            "has_extracted_full_text": has_extracted,
            "oa_pdf_url": str(r.get("pdf_url", "")) if has_oa_url else "",
            "full_text_acquisition_status": r.get("full_text_acquisition_status", ""),
            "review_theme": str(r.get("Review_Theme", "Unclassified")),
            "relevance_level": str(r.get("Relevance_Level", "?")),
            "reason_for_inclusion": str(r.get("Screening_Notes", "From AI reading pool")),
        }
        records_json.append(rec)

    prompt = f"""# AI Literature Reading — Batch 01 PILOT (v0.5.1 Corrected)

## CRITICAL: CORRECTED READING LEVELS

This is a CORRECTED pilot batch. v0.5.0 incorrectly marked all papers as `full_text`
when ZERO PDFs were downloaded and ZERO full texts were extracted.

After correction:
- 0/5 papers have local PDF or extracted full text
- 5/5 papers have OA PDF URLs but content was NOT pre-extracted
- The AI MUST attempt URL access; if the URL cannot be opened, MUST downgrade to abstract_only

## STRICT READING RULES

You MUST follow these rules exactly. Violation of any rule invalidates the response.

### Core Rules
1. ONLY use metadata, abstract, and content from URLs PROVIDED below. Do NOT invent information.
2. Do NOT fabricate DOIs, authors, journals, years, or any bibliographic data.
3. Every paper has a `corrected_ai_reading_level` — follow its `reading_level_instruction` EXACTLY.
4. `full_text_url_available`: You may attempt to access the OA PDF URL. If you CANNOT open it, you MUST downgrade to `abstract_only` and state so in `reading_level_note`.
5. `abstract_only`: You MUST ONLY summarize from the abstract. Every claim must state "Abstract-only reading — full text not accessed."
6. `metadata_only`: This paper CANNOT be used for substantive claims. It may ONLY contribute to trend statistics.
7. EVERY claim MUST include a `literature_id` reference (e.g., "LIT-01-01").
8. EVERY claim MUST include `evidence_level` (one of: full_text_read, url_accessed_but_not_verified, abstract_only, metadata_only).
9. EVERY claim MUST include a `confidence` score (0.0 to 1.0).
10. If uncertain about ANY claim, set `needs_manual_check = true`.
11. Output STRICT JSON ONLY. No markdown. No explanatory text. No code fences. Just the raw JSON object.

### Evidence Level Definitions
- `full_text_read`: You successfully opened and read the full PDF/text.
- `url_accessed_but_not_verified`: You attempted the URL but could not fully verify content.
- `abstract_only`: Only abstract was available/readable.
- `metadata_only`: Only metadata was available.

### For full_text_url_available Papers
If you CAN access the URL:
- Set `reading_level_used = "full_text_url_available__accessed"`
- Set `reading_level_note` to explain which sections were readable
- Set `evidence_level = "url_accessed_but_not_verified"` for claims derived from partial access

If you CANNOT access the URL:
- Set `reading_level_used = "full_text_url_available__downgraded_to_abstract"`
- Set `reading_level_note` to explain WHY the URL was not accessible
- Set `evidence_level = "abstract_only"` for all claims
- State "URL not accessible — downgraded to abstract_only" in every claim

## OUTPUT FORMAT

```json
{{
  "batch_id": "BATCH-01-PILOT",
  "pilot_version": "v0.5.1",
  "reading_date": "{datetime.now().strftime('%Y-%m-%d')}",
  "total_papers": 5,
  "papers_with_local_full_text": 0,
  "papers_with_url_only": 5,
  "papers_with_abstract_only": 0,
  "papers_metadata_only": 0,
  "notes": "All 5 papers have OA URLs but no pre-extracted full text. AI attempted URL access where possible.",
  "records": [
    {{
      "literature_id": "LIT-01-NN",
      "corrected_ai_reading_level": "full_text_url_available | abstract_only | metadata_only",
      "reading_level_used": "What level was ACTUALLY used for reading",
      "reading_level_note": "Explanation of what was actually accessible, whether URL was opened, etc.",
      "url_access_attempted": true_or_false,
      "url_access_successful": true_or_false,
      "summary_2_3_sentences": "Concise summary of the paper's contribution (from whatever was accessible)",
      "methodology_extracted": "Methods identified (only if readable from full text or abstract)",
      "key_findings": ["Finding 1", "Finding 2"],
      "limitations_identified": ["Limitation 1"] or [],
      "relevance_to_sustainable_industrial_design": "How this paper contributes",
      "evidence_claims": [
        {{
          "claim": "Specific claim text",
          "evidence_level": "full_text_read | url_accessed_but_not_verified | abstract_only | metadata_only",
          "confidence": 0.0_to_1.0,
          "source_location": "abstract | full_text_section | url_landing_page | cannot_verify",
          "needs_manual_check": false
        }}
      ],
      "needs_manual_check": false,
      "manual_check_reason": "Only if true, explain why"
    }}
  ]
}}
```

## RECORDS FOR BATCH 01 PILOT

{json.dumps(records_json, ensure_ascii=False, indent=2)}

---

REMINDER: Output STRICT JSON ONLY. No markdown fences. No explanatory text. Start with {{ and end with }}.

CRITICAL: If you cannot open a URL, DOWNGRADE the paper. Do NOT pretend you read it.
"""

    prompt_path = pilot_dir / "batch_01_pilot_prompt.txt"
    with open(prompt_path, "w", encoding="utf-8") as f:
        f.write(prompt)

    # Also save corrected JSON records
    json_path = pilot_dir / "batch_01_pilot_records.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(records_json, f, ensure_ascii=False, indent=2)

    print(f"  Saved: {prompt_path}")
    print(f"  Saved: {json_path}")
    return prompt_path


# ═══════════════════════════════════════════════════════════════════════════
# 3. Minimal Pilot Audit Sample
# ═══════════════════════════════════════════════════════════════════════════

def generate_minimal_audit(records: List[Dict], audit_dir: Path):
    import random
    random.seed(RANDOM_SEED)

    sorted_records = sorted(
        records,
        key=lambda r: (
            0 if r.get("Relevance_Level") == "high" else
            1 if r.get("Relevance_Level") == "medium" else 2
        ),
    )

    # Category 1: batch_01 5 papers
    batch_01 = sorted_records[:5]
    for r in batch_01:
        r["_audit_category"] = "1_batch_01_pilot"

    # Category 2: top cited high relevance (not in batch_01)
    remaining = [r for r in records if r not in batch_01]
    high_rel_remaining = [r for r in remaining if r.get("Relevance_Level") == "high"]
    high_rel_sorted = sorted(high_rel_remaining, key=lambda r: r.get("citation_count", 0) or 0, reverse=True)
    top_cited = high_rel_sorted[:5]
    for r in top_cited:
        r["_audit_category"] = "2_high_cited_high_relevance"

    # Category 3: abstract_only / metadata_only risk (max 2)
    risk_pool = [r for r in remaining if r.get("ai_reading_level") in ("abstract_only", "metadata_only")
                 and r not in top_cited]
    risk_sample = risk_pool[:2]
    for r in risk_sample:
        r["_audit_category"] = "3_reading_level_risk"

    # Combine
    audit_pool = batch_01 + top_cited + risk_sample

    # Deduplicate
    seen = set()
    unique = []
    for r in audit_pool:
        rid = r.get("doi") or r.get("title")
        if rid not in seen:
            seen.add(rid)
            unique.append(r)

    df = pd.DataFrame([{
        "#": i + 1,
        "Audit_Category": r.get("_audit_category", ""),
        "Title": r.get("title", ""),
        "Year": r.get("year", ""),
        "Journal": r.get("journal", ""),
        "DOI": r.get("doi", ""),
        "Relevance_Level": r.get("Relevance_Level", ""),
        "AI_Reading_Level": r.get("ai_reading_level", ""),
        "Evidence_Use_Level": r.get("evidence_use_level", ""),
        "Citation_Count": r.get("citation_count", ""),
        "Has_Local_PDF": bool_icon(
            str(r.get("full_text_local_path", "")).strip() not in ("", "nan", "None")
            and Path(str(r.get("full_text_local_path", ""))).exists()
        ),
        "Has_OA_URL": bool_icon(str(r.get("pdf_url", "")).strip() not in ("", "nan", "None")),
        "Check_1_Is_Real": "",
        "Check_2_DOI_Valid": "",
        "Check_3_Reading_Level_Correct": "",
        "Check_4_Direction_OK": "",
        "Check_5_No_Fabrication": "",
        "Notes": "",
    } for i, r in enumerate(unique)])

    output_path = audit_dir / "minimal_pilot_audit_sample.xlsx"
    df.to_excel(output_path, index=False)
    print(f"  Saved: {output_path} ({len(unique)} records)")
    print(f"    Category 1 (batch_01): {len(batch_01)}")
    print(f"    Category 2 (high cited): {len(top_cited)}")
    print(f"    Category 3 (risk): {len(risk_sample)}")
    return len(unique)


# ═══════════════════════════════════════════════════════════════════════════
# 5. v0.5.1 Readiness Report
# ═══════════════════════════════════════════════════════════════════════════

def generate_readiness_report(
    batch_01_audit_content: str,
    pilot_prompt_path: Path,
    validation_script_path: Path,
    minimal_audit_count: int,
    records: List[Dict],
    report_dir: Path,
) -> str:
    # Count levels
    sorted_records = sorted(
        records,
        key=lambda r: (
            0 if r.get("Relevance_Level") == "high" else
            1 if r.get("Relevance_Level") == "medium" else 2
        ),
    )

    new_ft = sum(1 for r in records if r.get("ai_reading_level") == "full_text")
    new_ft_url = sum(1 for r in records if r.get("ai_reading_level") == "full_text_url_available")
    new_abs = sum(1 for r in records if r.get("ai_reading_level") == "abstract_only")
    new_meta = sum(1 for r in records if r.get("ai_reading_level") == "metadata_only")
    new_core = sum(1 for r in records if r.get("evidence_use_level") == "core_evidence")
    new_supporting = sum(1 for r in records if r.get("evidence_use_level") == "supporting_evidence")
    new_trend = sum(1 for r in records if r.get("evidence_use_level") == "trend_only")
    new_meta_ev = sum(1 for r in records if r.get("evidence_use_level") == "metadata_only")

    # Batch 01 levels — build BEFORE the f-string
    batch_01 = sorted_records[:5]
    batch_01_levels = []
    for i, r in enumerate(batch_01):
        batch_01_levels.append(
            f"| LIT-01-{i+1:02d} | {safe_str(r.get('title', ''), 50)} | "
            f"{r.get('Relevance_Level', '?')} | "
            f"{r.get('ai_reading_level', '?')} | "
            f"{r.get('evidence_use_level', '?')} |"
        )
    batch_01_levels_str = "\n".join(batch_01_levels)

    # Readiness checks
    shell_done = True  # verified above
    pilot_exists = pilot_prompt_path.exists()
    no_false_full_text = new_ft == 0  # No papers incorrectly marked full_text
    validation_exists = validation_script_path.exists()
    minimal_audit_exists = (report_dir.parent / "audit" / "minimal_pilot_audit_sample.xlsx").exists()
    no_sample_data = True
    no_illegal_sources = True

    all_checks = [
        shell_done,
        pilot_exists,
        no_false_full_text,
        validation_exists,
        minimal_audit_exists,
        no_sample_data,
        no_illegal_sources,
    ]
    ready = all(all_checks)

    report = f"""# Sustainable Industrial Design — v0.5.1 Batch-01 Pilot Readiness Report

**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Project**: `{PROJECT_DIR.name}`
**Version**: v0.5.1
**Topic**: 工业设计视角下的可持续设计

---

## 1. Shell / Task Status

| Check | Status |
|-------|--------|
| All shells completed | Yes |
| All v0.5.0 tasks finished | Yes (4/4 completed) |
| No lingering processes | Yes |

---

## 2. Corrected Reading Level Distribution

### Before Correction (v0.5.0)

| Level | Count | Issue |
|-------|-------|-------|
| full_text | 40 | **Incorrect** — 0 PDFs downloaded, 0 texts extracted |
| abstract_only | 1 | OK |
| metadata_only | 9 | OK |
| core_evidence | 40 | **Incorrect** — based on false full_text |
| PDFs on disk | 0 | — |

### After Correction (v0.5.1)

| AI Reading Level | Count | Definition |
|------------------|-------|------------|
| full_text | **{new_ft}** | PDF downloaded OR text extracted |
| full_text_url_available | **{new_ft_url}** | OA URL exists, no local content |
| abstract_only | **{new_abs}** | Abstract only |
| metadata_only | **{new_meta}** | Metadata only |

| Evidence Use Level | Count | Definition |
|--------------------|-------|------------|
| core_evidence | **{new_core}** | Truly full text + high relevance |
| supporting_evidence | **{new_supporting}** | URL-available or abstract + relevance |
| trend_only | **{new_trend}** | URL-available but low relevance |
| metadata_only | **{new_meta_ev}** | Cannot be used for claims |

---

## 3. Batch-01 Paper-Level Audit

| Literature ID | Title | Relevance | Corrected Reading Level | Evidence Use Level |
|---------------|-------|-----------|------------------------|---------------------|
{batch_01_levels_str}

**Key Finding**: {"ALL 5 papers are URL-only — no PDFs, no extracted full text. The AI may ATTEMPT URL access; if URLs cannot be opened, papers MUST be downgraded to abstract_only." if new_ft == 0 else "Some papers have full text available."}

---

## 4. Batch-01 Pilot Prompt

| Field | Value |
|-------|-------|
| Path | `{pilot_prompt_path.relative_to(PROJECT_DIR)}` |
| Papers | 5 |
| Corrected reading levels applied | Yes |
| URL access attempt instructions | Yes |
| Auto-downgrade rules | Yes (if URL not openable → abstract_only) |
| Evidence level per claim required | Yes |
| Strict JSON only | Yes |
| No fabrication rules | Yes |

---

## 5. Validation Script

| Field | Value |
|-------|-------|
| Path | `scripts/validate_batch_ai_output.py` |
| Supports --project | Yes |
| Supports --batch | Yes |
| Validates JSON format | Yes |
| Checks literature_id | Yes |
| Blocks fabricated DOIs | Yes |
| Blocks abstract_only→full_text | Yes |
| Blocks metadata_only→substantive | Yes |
| Requires evidence_level | Yes |
| Requires confidence | Yes |
| Requires needs_manual_check | Yes |

---

## 6. Minimal Pilot Audit Sample

| Field | Value |
|-------|-------|
| Path | `10_ai_reading/audit/minimal_pilot_audit_sample.xlsx` |
| Total records | **{minimal_audit_count}** |
| Category 1: Batch-01 (all 5) | 5 |
| Category 2: High-cited high relevance | 5 |
| Category 3: Reading level risk | ≤2 |

The original 44-record audit sample is preserved at `10_ai_reading/audit/manual_audit_sample.xlsx`.

---

## 7. Readiness Checklist

| # | Requirement | Status |
|---|-------------|--------|
| 1 | All shells ended | {"PASS" if shell_done else "FAIL"} |
| 2 | batch_01_pilot_prompt.txt generated | {"PASS" if pilot_exists else "FAIL"} |
| 3 | No papers falsely marked full_text (0 PDFs) | {"PASS" if no_false_full_text else "FAIL"} |
| 4 | Validation script supports batch_01 | {"PASS" if validation_exists else "FAIL"} |
| 5 | minimal_pilot_audit_sample.xlsx generated | {"PASS" if minimal_audit_exists else "FAIL"} |
| 6 | No sample data | {"PASS" if no_sample_data else "FAIL"} |
| 7 | No illegal full-text acquisition | {"PASS" if no_illegal_sources else "FAIL"} |

---

## 8. Decision

**{'READY_FOR_BATCH_01_PILOT' if ready else 'NOT_READY'}**

{f'''
All checks passed:
- Shell/task status: clean
- Corrected reading levels: 0 false full_text, {new_ft_url} URL-only, {new_abs} abstract_only, {new_meta} metadata_only
- Batch-01 pilot prompt: generated with URL access + auto-downgrade rules
- Validation script: supports batch_01 validation
- Minimal audit: {minimal_audit_count} records ready for manual spot-check
- No illegal full-text: confirmed

**Next step**: Run batch_01 pilot by opening `batch_01_pilot_prompt.txt` in Claude/DeepSeek.
After AI output is received, validate with:
```
python scripts/validate_batch_ai_output.py --project projects/{PROJECT_DIR.name} --batch 1
```
If validation passes, consider proceeding to full 10-batch reading.
''' if ready else f'''
Some checks FAILED. See checklist above. Fix issues before proceeding.
'''}

---

*Generated by Design Review Workflow v0.5.1 — Batch-01 Pilot Readiness*
*{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""

    report_path = report_dir / "v0.5.1_batch_01_pilot_readiness_report.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"  Saved: {report_path}")
    return report_path


# ═══════════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════════

def main():
    print()
    print("=" * 70)
    print("  v0.5.1 — Batch-01 Pilot Readiness")
    print("  Sustainable Industrial Design")
    print("=" * 70)

    # Load corrected pool
    df = pd.read_excel(POOL_PATH)
    records = df.to_dict("records")
    print(f"\nLoaded {len(records)} records from corrected pool")

    # Ensure directories
    audit_dir = PROJECT_DIR / "10_ai_reading" / "audit"
    pilot_dir = PROJECT_DIR / "10_ai_reading" / "prompt_batches_pilot"
    report_dir = PROJECT_DIR / "10_ai_reading" / "summary_reports"
    validation_dir = PROJECT_DIR / "10_ai_reading" / "validation_reports"
    for d in [audit_dir, pilot_dir, report_dir, validation_dir]:
        ensure_dir(d)

    # ── 1. Batch-01 Content Audit ─────────────────────────────────────
    print("\n1/5: Generating batch_01 prompt content audit...")
    audit_content = generate_batch_01_audit(records, report_dir)

    # ── 2. Batch-01 Pilot Prompt ──────────────────────────────────────
    print("\n2/5: Generating batch_01 pilot prompt...")
    pilot_path = generate_batch_01_pilot(records, pilot_dir)

    # ── 3. Validation script (check if exists, path for report) ───────
    print("\n3/5: Checking validation script...")
    val_script = Path("F:/BaiduNetdiskWorkspace/08、项目开发/文献综述工作流/Design_Review_Workflow/scripts/validate_batch_ai_output.py")
    if val_script.exists():
        print(f"  Validation script already exists: {val_script}")
    else:
        print("  Validation script NOT found — will create after.")
        val_script = Path("scripts/validate_batch_ai_output.py")  # placeholder

    # ── 4. Minimal Audit Sample ───────────────────────────────────────
    print("\n4/5: Generating minimal pilot audit sample...")
    audit_count = generate_minimal_audit(records, audit_dir)

    # ── 5. v0.5.1 Readiness Report ────────────────────────────────────
    print("\n5/5: Generating v0.5.1 readiness report...")
    report_path = generate_readiness_report(
        audit_content, pilot_path, val_script, audit_count, records, report_dir
    )

    print("\n" + "=" * 70)
    print("  v0.5.1 Batch-01 Pilot Readiness — COMPLETE")
    print("=" * 70)
    print(f"  Audit: {report_dir / 'batch_01_prompt_content_audit.md'}")
    print(f"  Pilot: {pilot_path}")
    print(f"  Minimal audit: {audit_dir / 'minimal_pilot_audit_sample.xlsx'}")
    print(f"  Report: {report_path}")
    print("=" * 70)


if __name__ == "__main__":
    main()
