"""Rule-based relevance scoring for design research literature."""

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import pandas as pd
except ImportError:
    pd = None

from .config_loader import get_config


class RelevanceScorer:
    """Scores literature records by relevance to design research.

    Uses YAML-configurable rules. Never deletes records, only tags them.
    """

    def __init__(self):
        self.logger = logging.getLogger("DesignReview.RelevanceScorer")
        self.config = get_config()
        self._rules = None
        self.stats = {
            "total_scored": 0,
            "high": 0,
            "medium": 0,
            "low": 0,
            "exclude_candidate": 0,
            "average_score": 0.0,
        }

    @property
    def rules(self) -> Dict:
        if self._rules is None:
            self._rules = self.config.load_yaml("relevance_rules.yaml")
        return self._rules

    def score_all(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Score all records by relevance. Mutates records in place."""
        self.logger.info(f"Scoring relevance for {len(records)} records...")
        scores = []
        for r in records:
            score, level, decision, notes = self._score_record(r)
            r["Relevance_Score"] = score
            r["Relevance_Level"] = level
            r["Initial_Screening_Decision"] = decision
            r["Screening_Notes"] = notes
            scores.append(score)

        self.stats["total_scored"] = len(records)
        self.stats["high"] = sum(1 for s in scores if s >= self._threshold("high"))
        self.stats["medium"] = sum(
            1
            for s in scores
            if self._threshold("medium") <= s < self._threshold("high")
        )
        self.stats["low"] = sum(
            1
            for s in scores
            if self._threshold("low") <= s < self._threshold("medium")
        )
        self.stats["exclude_candidate"] = sum(
            1 for s in scores if s < self._threshold("low")
        )
        self.stats["average_score"] = (
            sum(scores) / len(scores) if scores else 0.0
        )

        self.logger.info(
            f"Scoring complete: {self.stats['high']} high, "
            f"{self.stats['medium']} medium, {self.stats['low']} low, "
            f"{self.stats['exclude_candidate']} exclude"
        )
        return records

    def _score_record(self, record: Dict[str, Any]) -> tuple:
        """Score a single record. Returns (score, level, decision, notes)."""
        scoring = self.rules.get("scoring", {})
        title = (record.get("title") or "").lower()
        abstract = (record.get("abstract") or "").lower()
        keywords = (record.get("keywords") or "").lower()
        doc_type = (record.get("document_type") or "").lower()
        year = record.get("year")
        is_sample = record.get("data_mode") == "SAMPLE"

        details = []
        total = 0

        # Title scoring
        title_score = 0
        for term in scoring.get("title_match", {}).get("terms", []):
            if term.lower() in title:
                title_score = scoring["title_match"].get("weight", 3)
                details.append(f"title_match({term}):+{title_score}")
                break
        if title_score == 0:
            for term in scoring.get("title_secondary_match", {}).get("terms", []):
                if term.lower() in title:
                    title_score = scoring["title_secondary_match"].get("weight", 2)
                    details.append(f"title_secondary({term}):+{title_score}")
                    break
        total += title_score

        # Abstract scoring
        abstract_score = 0
        for term in scoring.get("abstract_match", {}).get("terms", []):
            if term.lower() in abstract:
                abstract_score = scoring["abstract_match"].get("weight", 2)
                details.append(f"abstract({term}):+{abstract_score}")
                break
        total += abstract_score

        # Keywords scoring
        kw_score = 0
        for term in scoring.get("keyword_match", {}).get("terms", []):
            if term.lower() in keywords:
                kw_score = scoring["keyword_match"].get("weight", 2)
                details.append(f"keyword({term}):+{kw_score}")
                break
        total += kw_score

        # Non-design penalties (apply worst penalty found)
        combined = f"{title} {abstract} {keywords}"
        penalty = 0
        penalty_term = ""
        for rule in scoring.get("non_design_penalties", []):
            p = rule.get("penalty", 0)
            for term in rule.get("terms", []):
                if term.lower() in combined:
                    if p < penalty:  # more negative = worse
                        penalty = p
                        penalty_term = term
        if penalty < 0:
            details.append(f"nondesign({penalty_term}):{penalty}")
        total += penalty

        # Document type bonus/penalty
        dt_bonus = scoring.get("document_type", {}).get(doc_type, 0)
        if dt_bonus != 0:
            details.append(f"doctype({doc_type}):{dt_bonus:+d}")
        total += dt_bonus

        # Year bonus for post-cutoff AIGC topics
        year_bonus_cfg = scoring.get("year_bonus", {})
        cutoff = year_bonus_cfg.get("cutoff_year", 2022)
        if year and isinstance(year, (int, float)) and int(year) > cutoff:
            topic_kws = year_bonus_cfg.get("topic_keywords", [])
            for kw in topic_kws:
                if kw.lower() in combined:
                    yr_bonus = year_bonus_cfg.get("bonus", 1)
                    details.append(f"year_bonus({year}>{cutoff},{kw}):+{yr_bonus}")
                    total += yr_bonus
                    break

        # Determine level
        thresholds = scoring.get("thresholds", {"high": 6, "medium": 3, "low": 0})
        if total >= thresholds.get("high", 6):
            level = "high"
            decision = "include_candidate"
        elif total >= thresholds.get("medium", 3):
            level = "medium"
            decision = "include_candidate"
        elif total >= thresholds.get("low", 0):
            level = "low"
            decision = "maybe"
        else:
            level = "exclude_candidate"
            decision = "exclude_candidate"

        notes = (
            "|".join(details) + f"={total}"
            if details
            else f"no_matches={total}"
        )
        if is_sample:
            notes = "SAMPLE_DATA|" + notes
            decision = "needs_manual_check"

        return total, level, decision, notes

    def _threshold(self, level: str) -> int:
        return self.rules.get("scoring", {}).get("thresholds", {}).get(level, 0)

    def generate_report(self, project_dir: Path) -> Path:
        """Generate relevance scoring report."""
        report = f"""# Relevance Scoring Report

- **Total scored**: {self.stats['total_scored']}
- **Average score**: {self.stats['average_score']:.1f}

## Distribution

| Level | Count | Percent |
|-------|-------|--------|
| High (>= {self._threshold('high')}) | {self.stats['high']} | {self.stats['high'] / max(self.stats['total_scored'], 1) * 100:.1f}% |
| Medium ({self._threshold('medium')}-{self._threshold('high') - 1}) | {self.stats['medium']} | {self.stats['medium'] / max(self.stats['total_scored'], 1) * 100:.1f}% |
| Low ({self._threshold('low')}-{self._threshold('medium') - 1}) | {self.stats['low']} | {self.stats['low'] / max(self.stats['total_scored'], 1) * 100:.1f}% |
| Exclude (< {self._threshold('low')}) | {self.stats['exclude_candidate']} | {self.stats['exclude_candidate'] / max(self.stats['total_scored'], 1) * 100:.1f}% |

## Scoring Rules
- Title match: +{self.rules.get('scoring', {}).get('title_match', {}).get('weight', 3)} (primary), +{self.rules.get('scoring', {}).get('title_secondary_match', {}).get('weight', 2)} (secondary)
- Abstract match: +{self.rules.get('scoring', {}).get('abstract_match', {}).get('weight', 2)}
- Keyword match: +{self.rules.get('scoring', {}).get('keyword_match', {}).get('weight', 2)}
- Non-design penalty: varies
- Document type bonus: varies
- Year bonus: +{self.rules.get('scoring', {}).get('year_bonus', {}).get('bonus', 1)} (post-{self.rules.get('scoring', {}).get('year_bonus', {}).get('cutoff_year', 2022)} AIGC topics)

## Screening Decision Guide
- **include_candidate**: high or medium relevance → proceed to full-text review
- **maybe**: low relevance → requires manual screening
- **exclude_candidate**: very low relevance → likely exclude
- **needs_manual_check**: SAMPLE data or ambiguous scoring → human review required
"""
        filepath = project_dir / "03_metadata_cleaned" / "relevance_report.md"
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(report)
        self.logger.info(f"Relevance report saved: {filepath}")
        return filepath

    def save_results(
        self,
        records: List[Dict[str, Any]],
        project_dir: Path,
        prefix: str = "",
    ):
        """Save scored records to Excel."""
        if pd is None:
            self.logger.warning("pandas not available, skipping save")
            return
        out_dir = project_dir / "03_metadata_cleaned"
        out_dir.mkdir(parents=True, exist_ok=True)
        df = pd.DataFrame(records)
        filepath = out_dir / f"{prefix}quality_literature_matrix.xlsx"
        df.to_excel(filepath, index=False)
        self.logger.info(f"Quality matrix saved: {filepath}")
