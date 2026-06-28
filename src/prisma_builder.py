"""PRISMA flow diagram and statistics builder."""

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import pandas as pd
except ImportError:
    pd = None


class PRISMABuilder:
    """Builds PRISMA flow statistics, markdown, and SVG diagram."""

    def __init__(self):
        self.logger = logging.getLogger("DesignReview.PRISMABuilder")
        self.stats: Dict[str, int] = {}

    def build_prisma(
        self,
        records: List[Dict[str, Any]],
        project_dir: Path,
        dedup_stats: Optional[Dict[str, int]] = None,
        search_log: Optional[List[Dict[str, Any]]] = None,
        prefix: str = "",
    ) -> Dict[str, Path]:
        """Generate all PRISMA outputs. Returns paths dict."""
        self.stats = self._calculate_statistics(records, dedup_stats, search_log)

        xlsx_path = self._build_xlsx(project_dir, prefix)
        md_path = self._build_md(project_dir, prefix)
        svg_path = self._build_svg(project_dir, prefix)

        return {"xlsx": xlsx_path, "md": md_path, "svg": svg_path}

    def _calculate_statistics(
        self,
        records: List[Dict[str, Any]],
        dedup_stats: Optional[Dict] = None,
        search_log: Optional[List[Dict]] = None,
    ) -> Dict[str, int]:
        """Calculate 15 PRISMA statistics from records."""
        stats = {}

        # Identification
        stats["db_openalex"] = sum(
            1 for r in records if r.get("source_database") == "OpenAlex"
        )
        stats["db_crossref"] = sum(
            1 for r in records if r.get("source_database") == "Crossref"
        )
        stats["db_semantic_scholar"] = sum(
            1
            for r in records
            if r.get("source_database") == "Semantic Scholar"
        )
        # Also count from search log if available
        if search_log:
            for entry in search_log:
                db = entry.get("Database", "")
                cnt = entry.get("Returned_Count", 0)
                if db == "OpenAlex":
                    stats["db_openalex"] = max(stats["db_openalex"], cnt)
                elif db == "Crossref":
                    stats["db_crossref"] = max(stats["db_crossref"], cnt)
                elif db == "Semantic Scholar":
                    stats["db_semantic_scholar"] = max(stats["db_semantic_scholar"], cnt)

        stats["total_identified"] = (
            stats["db_openalex"] + stats["db_crossref"] + stats["db_semantic_scholar"]
        )
        if stats["total_identified"] == 0:
            stats["total_identified"] = len(records)

        # Other sources
        stats["other_sources"] = sum(
            1 for r in records if r.get("source_database") == "Local_Import"
        )

        # Deduplication
        if dedup_stats:
            stats["before_dedup"] = dedup_stats.get("total_input", stats["total_identified"])
            stats["duplicates_removed"] = dedup_stats.get("total_duplicates", 0)
            stats["after_dedup"] = dedup_stats.get("unique_output", len(records))
        else:
            stats["before_dedup"] = stats["total_identified"]
            stats["duplicates_removed"] = 0
            stats["after_dedup"] = len(records)

        # Screening (relevance)
        stats["screened"] = stats["after_dedup"]
        stats["high_relevance"] = sum(
            1 for r in records if r.get("Relevance_Level") == "high"
        )
        stats["medium_relevance"] = sum(
            1 for r in records if r.get("Relevance_Level") == "medium"
        )
        stats["low_relevance"] = sum(
            1 for r in records if r.get("Relevance_Level") == "low"
        )
        stats["excluded_by_rule"] = sum(
            1
            for r in records
            if r.get("Relevance_Level") == "exclude_candidate"
        )
        stats["manual_check_needed"] = sum(
            1
            for r in records
            if r.get("Initial_Screening_Decision") == "needs_manual_check"
        )

        # Full-text retrieval candidates
        stats["sought_fulltext"] = (
            stats["high_relevance"] + stats["medium_relevance"] + stats["low_relevance"]
        )

        # OA status
        stats["oa_available"] = sum(
            1 for r in records if r.get("open_access_status") == "open"
        )
        stats["oa_unavailable"] = sum(
            1
            for r in records
            if r.get("open_access_status") in ("closed", "no_doi", "unknown", "unchecked")
        )

        # Final candidates
        stats["final_candidates"] = stats["high_relevance"] + stats["medium_relevance"]

        return stats

    def _build_xlsx(self, project_dir: Path, prefix: str = "") -> Path:
        """Build PRISMA counts Excel."""
        if pd is None:
            self.logger.warning("pandas not available")
            return Path(".")
        out_dir = project_dir / "06_analysis"
        out_dir.mkdir(parents=True, exist_ok=True)

        rows = [
            ("Identification", "Records from OpenAlex", self.stats.get("db_openalex", 0)),
            ("Identification", "Records from Crossref", self.stats.get("db_crossref", 0)),
            ("Identification", "Records from Semantic Scholar", self.stats.get("db_semantic_scholar", 0)),
            ("Identification", "Records from other sources", self.stats.get("other_sources", 0)),
            ("Identification", "Total records identified", self.stats.get("total_identified", 0)),
            ("Screening", "Records before deduplication", self.stats.get("before_dedup", 0)),
            ("Screening", "Duplicates removed", self.stats.get("duplicates_removed", 0)),
            ("Screening", "Records after deduplication", self.stats.get("after_dedup", 0)),
            ("Screening", "Records screened (title/abstract)", self.stats.get("screened", 0)),
            ("Screening", "High relevance", self.stats.get("high_relevance", 0)),
            ("Screening", "Medium relevance", self.stats.get("medium_relevance", 0)),
            ("Screening", "Low relevance", self.stats.get("low_relevance", 0)),
            ("Screening", "Excluded by rule", self.stats.get("excluded_by_rule", 0)),
            ("Screening", "Needs manual check", self.stats.get("manual_check_needed", 0)),
            ("Eligibility", "Full-text sought for retrieval", self.stats.get("sought_fulltext", 0)),
            ("Eligibility", "OA full-text available", self.stats.get("oa_available", 0)),
            ("Eligibility", "OA full-text unavailable", self.stats.get("oa_unavailable", 0)),
            ("Included", "Final candidates for review", self.stats.get("final_candidates", 0)),
        ]
        df = pd.DataFrame(rows, columns=["Phase", "Statistic", "Count"])
        filepath = out_dir / f"{prefix}prisma_counts.xlsx"
        df.to_excel(filepath, index=False)
        self.logger.info(f"PRISMA counts saved: {filepath}")
        return filepath

    def _build_md(self, project_dir: Path, prefix: str = "") -> Path:
        """Build PRISMA flow markdown."""
        s = self.stats
        md = f"""# PRISMA Flow Diagram

## Identification
- Records from OpenAlex: **{s.get('db_openalex', 0)}**
- Records from Crossref: **{s.get('db_crossref', 0)}**
- Records from Semantic Scholar: **{s.get('db_semantic_scholar', 0)}**
- Records from other sources: **{s.get('other_sources', 0)}**
- **Total records identified: {s.get('total_identified', 0)}**

## Screening
- Records before deduplication: **{s.get('before_dedup', 0)}**
- Duplicates removed: **{s.get('duplicates_removed', 0)}**
- Records after deduplication: **{s.get('after_dedup', 0)}**
- Records screened (title/abstract): **{s.get('screened', 0)}**
  - High relevance: **{s.get('high_relevance', 0)}**
  - Medium relevance: **{s.get('medium_relevance', 0)}**
  - Low relevance: **{s.get('low_relevance', 0)}**
  - Excluded by rule: **{s.get('excluded_by_rule', 0)}**
  - Needs manual check: **{s.get('manual_check_needed', 0)}**

## Eligibility
- Full-text sought for retrieval: **{s.get('sought_fulltext', 0)}**
- OA full-text available: **{s.get('oa_available', 0)}**
- OA full-text unavailable: **{s.get('oa_unavailable', 0)}**

## Included
- **Final candidates for review synthesis: {s.get('final_candidates', 0)}**
"""
        filepath = project_dir / "06_analysis" / f"{prefix}prisma_flow.md"
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(md)
        self.logger.info(f"PRISMA markdown saved: {filepath}")
        return filepath

    def _build_svg(self, project_dir: Path, prefix: str = "") -> Path:
        """Build PRISMA flow SVG diagram."""
        s = self.stats
        # Coordinates for 4-phase PRISMA layout
        svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="800" height="900" viewBox="0 0 800 900">
  <style>
    text {{ font-family: Arial, Helvetica, sans-serif; font-size: 13px; }}
    .title {{ font-size: 16px; font-weight: bold; fill: #000; }}
    .phase {{ font-size: 14px; font-weight: bold; fill: #333; }}
    .count {{ font-size: 12px; fill: #555; }}
    .box {{ fill: #fff; stroke: #000; stroke-width: 2; }}
    .side {{ fill: #f5f5f5; stroke: #666; stroke-width: 1.5; }}
    .arrow {{ stroke: #333; stroke-width: 1.5; fill: none; marker-end: url(#arrowhead); }}
    .exclude {{ fill: #eee; stroke: #999; stroke-width: 1; stroke-dasharray: 4 3; }}
  </style>
  <defs>
    <marker id="arrowhead" markerWidth="10" markerHeight="7" refX="10" refY="3.5" orient="auto">
      <polygon points="0 0, 10 3.5, 0 7" fill="#333"/>
    </marker>
  </defs>

  <!-- Phase 1: Identification -->
  <rect x="50" y="20" width="700" height="180" class="box" rx="4"/>
  <text x="370" y="45" text-anchor="middle" class="phase">Identification</text>

  <rect x="80" y="60" width="200" height="40" class="side" rx="2"/>
  <text x="180" y="84" text-anchor="middle">OpenAlex (n={s.get('db_openalex', 0)})</text>

  <rect x="300" y="60" width="200" height="40" class="side" rx="2"/>
  <text x="400" y="84" text-anchor="middle">Crossref (n={s.get('db_crossref', 0)})</text>

  <rect x="520" y="60" width="200" height="40" class="side" rx="2"/>
  <text x="620" y="84" text-anchor="middle">Semantic Scholar (n={s.get('db_semantic_scholar', 0)})</text>

  <text x="400" y="140" text-anchor="middle">Total records identified: n={s.get('total_identified', 0)}</text>
  <text x="400" y="160" text-anchor="middle" class="count">(including n={s.get('other_sources', 0)} from other sources)</text>

  <!-- Arrow 1→2 -->
  <line x1="400" y1="200" x2="400" y2="230" class="arrow"/>

  <!-- Phase 2: Screening -->
  <rect x="50" y="230" width="700" height="260" class="box" rx="4"/>
  <text x="370" y="255" text-anchor="middle" class="phase">Screening</text>

  <text x="80" y="278">Records before dedup: {s.get('before_dedup', 0)}</text>

  <rect x="540" y="260" width="190" height="35" class="exclude" rx="2"/>
  <text x="635" y="282" text-anchor="middle" class="count">Duplicates removed</text>
  <text x="635" y="293" text-anchor="middle" class="count">n={s.get('duplicates_removed', 0)}</text>

  <text x="80" y="310">Records screened: {s.get('screened', 0)}</text>

  <rect x="80" y="325" width="150" height="40" class="side" rx="2"/>
  <text x="155" y="345" text-anchor="middle">High: {s.get('high_relevance', 0)}</text>
  <text x="155" y="358" text-anchor="middle" class="count">include candidate</text>

  <rect x="250" y="325" width="150" height="40" class="side" rx="2"/>
  <text x="325" y="345" text-anchor="middle">Medium: {s.get('medium_relevance', 0)}</text>
  <text x="325" y="358" text-anchor="middle" class="count">include candidate</text>

  <rect x="420" y="325" width="150" height="40" class="side" rx="2"/>
  <text x="495" y="345" text-anchor="middle">Low: {s.get('low_relevance', 0)}</text>
  <text x="495" y="358" text-anchor="middle" class="count">manual check</text>

  <rect x="540" y="380" width="190" height="95" class="exclude" rx="2"/>
  <text x="635" y="400" text-anchor="middle" class="count">Excluded by rule</text>
  <text x="635" y="415" text-anchor="middle" class="count">n={s.get('excluded_by_rule', 0)}</text>
  <text x="635" y="435" text-anchor="middle" class="count" font-size="10">(low relevance score)</text>
  <text x="635" y="455" text-anchor="middle" class="count">Manual check: {s.get('manual_check_needed', 0)}</text>

  <!-- Arrow 2→3 -->
  <line x1="400" y1="490" x2="400" y2="520" class="arrow"/>

  <!-- Phase 3: Eligibility -->
  <rect x="50" y="520" width="700" height="150" class="box" rx="4"/>
  <text x="370" y="545" text-anchor="middle" class="phase">Eligibility</text>

  <text x="80" y="575">Full-text sought for retrieval: n={s.get('sought_fulltext', 0)}</text>

  <rect x="80" y="590" width="240" height="45" class="side" rx="2"/>
  <text x="200" y="610" text-anchor="middle">OA full-text available: {s.get('oa_available', 0)}</text>
  <text x="200" y="626" text-anchor="middle" class="count">no download needed</text>

  <rect x="420" y="590" width="240" height="45" class="side" rx="2"/>
  <text x="540" y="610" text-anchor="middle">OA unavailable: {s.get('oa_unavailable', 0)}</text>
  <text x="540" y="626" text-anchor="middle" class="count">manual retrieval needed</text>

  <!-- Arrow 3→4 -->
  <line x1="400" y1="670" x2="400" y2="700" class="arrow"/>

  <!-- Phase 4: Included -->
  <rect x="150" y="700" width="500" height="80" class="box" rx="4" stroke-width="3"/>
  <text x="400" y="728" text-anchor="middle" class="phase">Included in Review</text>
  <text x="400" y="755" text-anchor="middle" font-size="18" font-weight="bold">
    Final candidates: n={s.get('final_candidates', 0)}
  </text>

  <!-- Footer -->
  <text x="400" y="850" text-anchor="middle" class="count">
    Design Review Workflow v0.3.0 | PRISMA 2020 Flow Diagram (adapted)
  </text>
</svg>'''
        filepath = project_dir / "06_analysis" / f"{prefix}prisma_flow.svg"
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(svg)
        self.logger.info(f"PRISMA SVG saved: {filepath}")
        return filepath
