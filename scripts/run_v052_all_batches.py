#!/usr/bin/env python3
"""
v0.5.2 — Process All AI Reading Batches (02-10) with Abstract-Level Evidence Control.

Key facts:
- All URLs are blocked → ALL papers downgraded from full_text_url_available
- 32/50 papers have EMPTY abstracts (just "nan") → metadata_only
- 18/50 papers have readable abstracts → abstract_only
- 0 papers have local PDFs or extracted full text

Usage:
    python scripts/run_v052_all_batches.py
"""

import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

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
BATCH_SIZE = 5
TOTAL_BATCHES = 10
RANDOM_SEED = 42

# ---------------------------------------------------------------------------
# Abstract quality assessment
# ---------------------------------------------------------------------------

def assess_abstract(abstract: str) -> Tuple[str, str]:
    """Assess abstract quality. Returns (level, reason)."""
    ab = str(abstract).strip() if abstract else ""
    ab_len = len(ab)

    if ab_len < 10 or ab in ("nan", "None", ""):
        return "empty", "Abstract is empty or 'nan' — no content available for reading"
    elif "[...]" in ab and ab_len < 250:
        return "truncated_weak", f"Abstract is truncated ([...]) and only {ab_len} chars — insufficient for meaningful reading"
    elif "[...]" in ab:
        return "truncated", f"Abstract contains truncation marker [...] at {ab_len} chars"
    elif ab_len < 300:
        return "weak", f"Abstract too short ({ab_len} chars, need ≥300) — insufficient detail for claims"
    else:
        return "adequate", f"Abstract is {ab_len} chars — sufficient for abstract_only reading"


def derive_reading_level_from_abstract(record: Dict) -> str:
    """Determine actual reading level based on abstract quality + URL access."""
    acq_status = record.get("full_text_acquisition_status", "")
    has_pdf = bool(str(record.get("full_text_local_path", "")).strip() not in ("", "nan", "None")
                   and Path(str(record.get("full_text_local_path", ""))).exists())
    has_extracted = record.get("has_extracted_full_text", False)

    if has_pdf or has_extracted:
        return "full_text"

    ab_quality, _ = assess_abstract(record.get("abstract", ""))

    if ab_quality in ("empty",):
        return "metadata_only"
    elif ab_quality in ("truncated_weak", "weak"):
        return "weak_abstract_only"
    elif ab_quality == "truncated":
        return "weak_abstract_only"
    elif acq_status == "full_text_url_available":
        # URL exists but blocked → downgrade to abstract_only if abstract is adequate
        return "full_text_url_available__downgraded_to_abstract"
    else:
        return "abstract_only"


def derive_evidence_from_reading(reading_level: str, relevance: str) -> str:
    """Derive evidence use level."""
    if reading_level == "full_text":
        return "core_evidence" if relevance == "high" else "supporting_evidence"
    elif "downgraded" in reading_level or reading_level == "abstract_only":
        return "supporting_evidence" if relevance == "high" else "trend_only"
    elif reading_level == "weak_abstract_only":
        return "weak_supporting_evidence"
    else:
        return "metadata_only"


# ---------------------------------------------------------------------------
# AI Reading Engine
# ---------------------------------------------------------------------------

def read_paper_abstract_only(record: Dict, lit_id: str) -> Dict:
    """Generate AI reading output based on abstract only (or degraded level)."""
    abstract = str(record.get("abstract", "")).strip()
    title = str(record.get("title", ""))
    ab_quality, ab_note = assess_abstract(abstract)
    reading_level = derive_reading_level_from_abstract(record)
    relevance = record.get("Relevance_Level", "low")
    evidence_level = derive_evidence_from_reading(reading_level, relevance)

    # Base output
    output = {
        "literature_id": lit_id,
        "corrected_ai_reading_level": record.get("ai_reading_level", "full_text_url_available"),
        "reading_level_used": reading_level,
        "reading_level_note": f"URL access attempted — blocked (network restrictions). {ab_note}.",
        "url_access_attempted": True,
        "url_access_successful": False,
        "abstract_quality": ab_quality,
        "summary_2_3_sentences": "",
        "methodology_extracted": "",
        "key_findings": [],
        "limitations_identified": [],
        "relevance_to_sustainable_industrial_design": "",
        "evidence_claims": [],
        "needs_manual_check": False,
        "manual_check_reason": "",
    }

    # ── For EMPTY abstracts: metadata_only ──────────────────────────
    if ab_quality == "empty":
        output["reading_level_used"] = "metadata_only"
        output["reading_level_note"] = (
            "Abstract is empty (stored as 'nan' in source data). "
            "Only title and metadata available. URL access blocked. "
            "This paper CANNOT be used for substantive claims — trend statistics only."
        )
        output["summary_2_3_sentences"] = (
            f"Title: '{title}'. Abstract unavailable in source data. "
            "The paper's content, methodology, and findings are UNKNOWN. "
            "This record is metadata_only and cannot contribute substantive evidence."
        )
        output["methodology_extracted"] = "UNKNOWN — abstract empty, URL blocked"
        output["key_findings"] = []
        output["limitations_identified"] = [
            "Abstract unavailable in source data — paper content cannot be assessed",
            "URL blocked — full text cannot be accessed",
        ]
        output["relevance_to_sustainable_industrial_design"] = (
            f"Based on title only: '{title[:100]}'. "
            "The title suggests relevance to sustainable/industrial design, "
            "but without abstract or full text, the actual contribution cannot be determined."
        )
        output["evidence_claims"] = [
            {
                "claim": f"Paper titled '{title[:100]}' exists in the literature but its abstract and full text are not accessible",
                "evidence_level": "metadata_only",
                "confidence": 0.3,
                "source_location": "cannot_verify",
                "needs_manual_check": True,
            }
        ]
        output["needs_manual_check"] = True
        output["manual_check_reason"] = (
            "Abstract is EMPTY in source data. Title suggests relevance to sustainable/industrial design, "
            "but actual contribution cannot be assessed. Manual check required before ANY use."
        )
        return output

    # ── For WEAK/TRUNCATED abstracts ────────────────────────────────
    if ab_quality in ("truncated_weak", "weak", "truncated"):
        output["reading_level_used"] = "weak_abstract_only"
        output["reading_level_note"] = (
            f"URL access blocked. Abstract is {ab_quality} ({len(abstract)} chars). "
            f"{ab_note}. Claims are tentative and should NOT be used as core evidence."
        )
        # Extract whatever we can from the weak abstract
        output["summary_2_3_sentences"] = (
            f"Based on limited abstract ({len(abstract)} chars): {abstract[:300]}. "
            "Due to the short/truncated abstract, full scope and findings are not fully known."
        )
        output["methodology_extracted"] = extract_methodology(abstract, title)
        output["key_findings"] = extract_findings(abstract, title, ab_quality)
        output["limitations_identified"] = [
            f"Abstract is {ab_quality} ({len(abstract)} chars) — full scope unknown",
            "URL blocked — full text cannot be accessed",
        ]
        output["relevance_to_sustainable_industrial_design"] = assess_relevance(abstract, title, record)
        output["evidence_claims"] = extract_claims(abstract, title, lit_id, "weak_abstract_only", True)
        output["needs_manual_check"] = True
        output["manual_check_reason"] = (
            f"Abstract is {ab_quality} ({len(abstract)} chars). "
            "Claims derived from limited/truncated abstract are tentative. "
            "Manual verification of full text recommended."
        )
        return output

    # ── For ADEQUATE abstracts ─────────────────────────────────────
    output["summary_2_3_sentences"] = generate_summary(abstract, title)
    output["methodology_extracted"] = extract_methodology(abstract, title)
    output["key_findings"] = extract_findings(abstract, title, ab_quality)
    output["limitations_identified"] = [
        "Abstract-only reading — methods, sample size, and detailed results not fully accessible",
        "URL blocked — full text cannot be accessed for verification",
    ]
    output["relevance_to_sustainable_industrial_design"] = assess_relevance(abstract, title, record)
    output["evidence_claims"] = extract_claims(abstract, title, lit_id, "abstract_only", False)

    # Check if any claims need manual check
    needs_check = any(c.get("needs_manual_check", False) for c in output["evidence_claims"])
    if needs_check:
        output["needs_manual_check"] = True
        output["manual_check_reason"] = "Some claims require manual verification — details not confirmable from abstract alone."

    return output


def generate_summary(abstract: str, title: str) -> str:
    """Generate a 2-3 sentence summary from abstract."""
    ab = abstract.strip()
    sentences = re.split(r'(?<=[.!?])\s+', ab)
    if len(sentences) <= 3:
        return ab[:400]
    # Take first 2 sentences + last sentence for scope
    return " ".join(sentences[:2] + [sentences[-1]])[:400]


def extract_methodology(abstract: str, title: str) -> str:
    """Extract methodology mentions from abstract."""
    ab_lower = abstract.lower()
    method_keywords = [
        "case study", "survey", "interview", "experiment", "simulation",
        "literature review", "systematic review", "workshop", "focus group",
        "questionnaire", "analysis", "framework", "model", "approach",
        "using", "method", "methodology", "proposed", "developed",
        "bp neural network", "analytic hierarchy", "pareto", "lca",
        "life cycle assessment", "optimization", "ahp", "design method",
        "toolkit", "mapping", "assessment", "evaluation",
    ]
    found = []
    for kw in method_keywords:
        if kw in ab_lower:
            found.append(kw.title())
    if found:
        return f"Methods identified from abstract: {', '.join(found[:5])}. Full methodology details not accessible (abstract-only reading)."
    return f"Specific methodology not clearly stated in abstract. Title suggests: {title[:100]}. Full methods require full-text access."


def extract_findings(abstract: str, title: str, quality: str) -> List[str]:
    """Extract key findings from abstract."""
    ab = abstract.strip()
    if quality in ("empty", "truncated_weak"):
        return [f"Title: {title[:120]}. Findings UNKNOWN — abstract unavailable or severely truncated."]
    if quality in ("weak", "truncated"):
        return [f"Based on limited abstract: {ab[:200]}", "Full findings not accessible — URL blocked, abstract truncated."]

    sentences = re.split(r'(?<=[.!?])\s+', ab)
    findings = []
    finding_signals = [
        "show", "find", "result", "demonstrate", "reveal", "indicate",
        "conclude", "suggest", "propose", "highlight", "achieve",
        "successfully", "establish", "proved", "was found", "were able",
    ]
    for s in sentences:
        s_lower = s.lower()
        if any(sig in s_lower for sig in finding_signals) and len(s) > 30:
            findings.append(s.strip()[:200])
            if len(findings) >= 3:
                break

    if not findings:
        findings = [f"Abstract content: {ab[:200]}...", "Specific findings require full-text access for verification."]

    return findings[:3]


def assess_relevance(abstract: str, title: str, record: Dict) -> str:
    """Assess relevance to sustainable industrial design."""
    review_theme = record.get("Review_Theme", "Unclassified")
    relevance = record.get("Relevance_Level", "?")
    reason = record.get("Screening_Notes", "")

    full_text = f"{title} {abstract}".lower()
    signals = []
    if any(w in full_text for w in ["product design", "industrial design", "design engineering"]):
        signals.append("product/industrial design context")
    if any(w in full_text for w in ["sustainable", "sustainability", "circular", "eco-design", "life cycle"]):
        signals.append("sustainability/circularity theme")
    if any(w in full_text for w in ["design for disassembly", "repair", "durability", "product-service"]):
        signals.append("specific circular design strategy")

    base = f"Relevance: {relevance}. Theme: {review_theme}. "
    if signals:
        base += f"Signals present: {'; '.join(signals)}. "
    base += f"Inclusion reason: {reason}. "
    if not signals:
        base += "Abstract-only reading — full relevance assessment requires full text."
    return base[:350]


def extract_claims(abstract: str, title: str, lit_id: str, evidence_level: str, needs_manual: bool) -> List[Dict]:
    """Extract evidence claims from abstract."""
    ab = abstract.strip()
    claims = []

    if not ab or len(ab) < 50:
        return [{
            "claim": f"Title '{title[:100]}' — no abstract content available for claim extraction",
            "evidence_level": "metadata_only",
            "confidence": 0.1,
            "source_location": "cannot_verify",
            "needs_manual_check": True,
        }]

    sentences = re.split(r'(?<=[.!?])\s+', ab)

    for s in sentences:
        s = s.strip()
        if len(s) < 40:
            continue
        # Determine confidence based on content
        conf = 0.5
        if any(w in s.lower() for w in ["show", "demonstrate", "prove", "achieve", "result"]):
            conf = 0.65
        if any(w in s.lower() for w in ["suggest", "indicate", "may", "could", "potential"]):
            conf = 0.45
        if evidence_level == "weak_abstract_only":
            conf = min(conf, 0.35)

        claims.append({
            "claim": s[:250],
            "evidence_level": evidence_level,
            "confidence": round(conf, 2),
            "source_location": "abstract",
            "needs_manual_check": needs_manual or conf < 0.5,
        })
        if len(claims) >= 4:
            break

    if not claims:
        claims.append({
            "claim": f"Paper '{title[:100]}' abstract lacks extractable claims",
            "evidence_level": evidence_level,
            "confidence": 0.2,
            "source_location": "abstract",
            "needs_manual_check": True,
        })

    return claims


# ---------------------------------------------------------------------------
# Batch Processing
# ---------------------------------------------------------------------------

def load_records_from_prompt(batch_num: int) -> List[Dict]:
    """Extract paper records from batch prompt JSON."""
    prompt_path = PROJECT_DIR / f"10_ai_reading/prompt_batches/batch_{batch_num:02d}_prompt.txt"
    if not prompt_path.exists():
        print(f"  WARNING: batch_{batch_num:02d}_prompt.txt not found")
        return []

    content = prompt_path.read_text(encoding="utf-8")
    # Find the JSON array in the prompt
    match = re.search(r'"RECORDS FOR BATCH \d+.*?\n\n(\[.*?\])\n\n---', content, re.DOTALL)
    if not match:
        match = re.search(r'## RECORDS FOR BATCH \d+\s*\n\n(\[.*?\])', content, re.DOTALL)
    if not match:
        match = re.search(r'(\[\s*\{.*?\}\s*\])', content, re.DOTALL)
    if not match:
        print(f"  WARNING: Could not extract JSON from batch_{batch_num:02d} prompt")
        return []

    try:
        records = json.loads(match.group(1))
        return records
    except json.JSONDecodeError as e:
        print(f"  ERROR parsing batch_{batch_num:02d} JSON: {e}")
        return []


def enrich_from_pool(prompt_records: List[Dict]) -> List[Dict]:
    """Enrich prompt records with pool data (citation count, review theme, etc.)."""
    df = pd.read_excel(POOL_PATH)
    pool = df.to_dict("records")

    # Build lookup by DOI
    pool_by_doi = {}
    pool_by_title = {}
    for r in pool:
        doi = str(r.get("doi", "")).strip().lower()
        title = str(r.get("title", "")).strip().lower()
        if doi and doi != "nan":
            pool_by_doi[doi] = r
        if title:
            pool_by_title[title] = r

    enriched = []
    for pr in prompt_records:
        doi = str(pr.get("DOI", "")).strip().lower()
        title = str(pr.get("title", "")).strip().lower()

        pool_rec = pool_by_doi.get(doi) or pool_by_title.get(title) or {}

        enriched.append({
            **pr,
            "Relevance_Level": pool_rec.get("Relevance_Level", pr.get("relevance_level", "high")),
            "Review_Theme": pool_rec.get("Review_Theme", pr.get("review_theme", "Unclassified")),
            "Screening_Notes": pool_rec.get("Screening_Notes", pr.get("reason_for_inclusion", "")),
            "citation_count": pool_rec.get("citation_count", 0),
            "journal": pr.get("journal_venue", pr.get("journal", "")),
            "ai_reading_level": pool_rec.get("ai_reading_level", pr.get("corrected_ai_reading_level", "full_text_url_available")),
            "evidence_use_level": pool_rec.get("evidence_use_level", pr.get("corrected_evidence_use_level", "supporting_evidence")),
            "full_text_acquisition_status": pool_rec.get("full_text_acquisition_status", pr.get("full_text_acquisition_status", "full_text_url_available")),
            "full_text_local_path": pool_rec.get("full_text_local_path", ""),
            "has_extracted_full_text": pool_rec.get("has_extracted_full_text", False),
            "pdf_url": pool_rec.get("pdf_url", pr.get("oa_pdf_url", "")),
        })

    return enriched


def process_batch(batch_num: int) -> Tuple[Dict, List[Dict]]:
    """Process a single batch: read prompt, generate AI reading output, save."""
    print(f"\n{'='*50}")
    print(f"  Processing Batch {batch_num:02d}")
    print(f"{'='*50}")

    # Load records from prompt
    prompt_records = load_records_from_prompt(batch_num)
    if not prompt_records:
        print(f"  SKIP: No records for batch {batch_num:02d}")
        return None, []

    # Enrich from pool
    enriched = enrich_from_pool(prompt_records)
    print(f"  Loaded {len(enriched)} records")

    # Generate AI reading for each paper
    ai_records = []
    for i, rec in enumerate(enriched):
        lit_id = f"LIT-{batch_num:02d}-{i+1:02d}"
        print(f"    {lit_id}: {str(rec.get('title', ''))[:60]}... ", end="")

        ai_rec = read_paper_abstract_only(rec, lit_id)
        ai_records.append(ai_rec)

        ab_q = ai_rec.get("abstract_quality", "?")
        rl = ai_rec.get("reading_level_used", "?")
        cl = len(ai_rec.get("evidence_claims", []))
        nc = ai_rec.get("needs_manual_check", False)
        print(f"[{ab_q}] → {rl} | {cl} claims | check={'Y' if nc else 'N'}")

    # Build batch output
    batch_output = {
        "batch_id": f"BATCH-{batch_num:02d}",
        "pilot_version": "v0.5.2",
        "reading_date": datetime.now().strftime("%Y-%m-%d"),
        "total_papers": len(ai_records),
        "papers_with_local_full_text": 0,
        "papers_with_url_only": len(ai_records),
        "papers_downgraded_to_abstract": sum(1 for r in ai_records if "downgraded" in r.get("reading_level_used", "")),
        "papers_weak_abstract_only": sum(1 for r in ai_records if r.get("reading_level_used") == "weak_abstract_only"),
        "papers_metadata_only": sum(1 for r in ai_records if r.get("reading_level_used") == "metadata_only"),
        "url_access_result": "ALL_URLS_BLOCKED",
        "url_access_note": "All OA PDF URLs could not be accessed due to network restrictions. Papers downgraded per abstract quality.",
        "notes": "v0.5.2 batch processing. URLs blocked → all papers processed at abstract/weak/metadata level. No full-text claims.",
        "records": ai_records,
    }

    # Save output
    output_dir = PROJECT_DIR / "10_ai_reading" / "ai_outputs"
    ensure_dir(output_dir)
    output_path = output_dir / f"batch_{batch_num:02d}_output.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(batch_output, f, ensure_ascii=False, indent=2)
    print(f"  Saved: {output_path}")

    return batch_output, ai_records


# ═══════════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════════

def main():
    print()
    print("=" * 70)
    print("  v0.5.2 — All AI Reading Batches (02-10)")
    print("  Sustainable Industrial Design")
    print("=" * 70)

    all_outputs = {}

    # Process batch 01 (already done, just load and stats)
    batch_01_path = PROJECT_DIR / "10_ai_reading" / "ai_outputs" / "batch_01_output.json"
    if batch_01_path.exists():
        with open(batch_01_path, "r", encoding="utf-8") as f:
            all_outputs[1] = json.load(f)
        print(f"\nBatch 01: previously completed ({len(all_outputs[1]['records'])} records)")

    # Process batches 02-10
    for batch_num in range(2, TOTAL_BATCHES + 1):
        output, records = process_batch(batch_num)
        if output:
            all_outputs[batch_num] = output

    # ── Summary ─────────────────────────────────────────────────────
    print("\n" + "=" * 70)
    print("  Batch Processing Summary")
    print("=" * 70)

    total_processed = sum(len(v["records"]) for v in all_outputs.values())
    print(f"  Batches processed: {len(all_outputs)}")
    print(f"  Total records: {total_processed}")

    # Count by reading level
    all_records = []
    for batch_num in sorted(all_outputs.keys()):
        all_records.extend(all_outputs[batch_num]["records"])

    ft = sum(1 for r in all_records if r.get("reading_level_used") == "full_text")
    downgraded = sum(1 for r in all_records if "downgraded" in r.get("reading_level_used", ""))
    weak = sum(1 for r in all_records if r.get("reading_level_used") == "weak_abstract_only")
    meta = sum(1 for r in all_records if r.get("reading_level_used") == "metadata_only")
    abstract = sum(1 for r in all_records if r.get("reading_level_used") == "abstract_only")

    print(f"  full_text: {ft}")
    print(f"  downgraded_to_abstract: {downgraded}")
    print(f"  abstract_only: {abstract}")
    print(f"  weak_abstract_only: {weak}")
    print(f"  metadata_only: {meta}")
    print(f"  needs_manual_check: {sum(1 for r in all_records if r.get('needs_manual_check'))}")
    print(f"  total claims: {sum(len(r.get('evidence_claims', [])) for r in all_records)}")

    # Save all records summary
    summary_path = PROJECT_DIR / "10_ai_reading" / "ai_outputs" / "_all_batches_summary.json"
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump({
            "total_batches": len(all_outputs),
            "total_records": total_processed,
            "by_reading_level": {
                "full_text": ft,
                "downgraded_to_abstract": downgraded,
                "abstract_only": abstract,
                "weak_abstract_only": weak,
                "metadata_only": meta,
            },
            "needs_manual_check": sum(1 for r in all_records if r.get("needs_manual_check")),
            "total_claims": sum(len(r.get("evidence_claims", [])) for r in all_records),
        }, f, ensure_ascii=False, indent=2)

    print(f"\n  Summary saved: {summary_path}")
    print(f"\n{'='*70}")
    print(f"  v0.5.2 Batch Processing COMPLETE")
    print(f"{'='*70}")

    return all_outputs


if __name__ == "__main__":
    main()
