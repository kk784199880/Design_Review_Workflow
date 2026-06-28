"""Rule-based classification for design research literature."""

import logging
from pathlib import Path
from typing import Any, Dict, List

try:
    import pandas as pd
except ImportError:
    pd = None

from .config_loader import get_config


class Classifier:
    """Classifies literature by theme, method, and theory using YAML rules."""

    def __init__(self):
        self.logger = logging.getLogger("DesignReview.Classifier")
        self.config = get_config()
        self._rules = None
        self.stats = {"total": 0, "theme_classified": 0, "method_classified": 0, "theory_classified": 0}

    @property
    def rules(self) -> Dict:
        if self._rules is None:
            self._rules = self.config.load_yaml("classification_rules.yaml")
        return self._rules

    def classify_all(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Classify all records. Mutates in place."""
        self.logger.info(f"Classifying {len(records)} records...")
        for r in records:
            theme, method, theory, confidence, notes = self._classify_record(r)
            r["Review_Theme"] = theme
            r["Research_Method"] = method
            r["Theory_Framework"] = theory
            r["Classification_Confidence"] = confidence
            r["Classification_Notes"] = notes

        self.stats["total"] = len(records)
        self.stats["theme_classified"] = sum(
            1 for r in records if r.get("Review_Theme") != "Unclassified"
        )
        self.stats["method_classified"] = sum(
            1 for r in records if r.get("Research_Method") != "Unclear"
        )
        self.stats["theory_classified"] = sum(
            1 for r in records if r.get("Theory_Framework") != "Unclear"
        )
        self.logger.info(
            f"Classification complete: {self.stats['theme_classified']} themes, "
            f"{self.stats['method_classified']} methods, {self.stats['theory_classified']} theories"
        )
        return records

    def _classify_record(self, record: Dict[str, Any]) -> tuple:
        """Classify a single record. Returns (theme, method, theory, confidence, notes)."""
        title = (record.get("title") or "").lower()
        abstract = (record.get("abstract") or "").lower()
        keywords = (record.get("keywords") or "").lower()
        combined = f"{title} {abstract} {keywords}"

        theme, theme_hits, theme_weight = self._match_best("themes", combined)
        method, method_hits, _ = self._match_best("methods", combined)
        theory, theory_hits, _ = self._match_best("theories", combined)

        confidence = self._calc_confidence(theme_hits, method_hits, theory_hits, theme_weight)
        notes_parts = []
        if theme_hits > 0:
            notes_parts.append(f"Theme_matches:{theme_hits}")
        if method_hits > 0:
            notes_parts.append(f"Method_matches:{method_hits}")
        if theory_hits > 0:
            notes_parts.append(f"Theory_matches:{theory_hits}")
        if not notes_parts:
            notes_parts.append("No_keyword_matches")

        if record.get("data_mode") == "SAMPLE":
            notes_parts.append("SAMPLE_DATA")

        return theme, method, theory, confidence, "; ".join(notes_parts)

    def _match_best(self, category: str, text: str) -> tuple:
        """Return (best_match_name, hit_count, weight) for a category."""
        entries = self.rules.get(category, [])
        best_name = "Unclassified" if category == "themes" else "Unclear"
        best_hits = 0
        best_weight = "low"

        for entry in entries:
            hits = 0
            for kw in entry.get("keywords", []):
                if kw.lower() in text:
                    hits += 1
            if hits > best_hits:
                best_hits = hits
                best_name = entry.get("name", best_name)
                best_weight = entry.get("weight", "low")

        return best_name, best_hits, best_weight

    def _calc_confidence(self, theme_hits: int, method_hits: int, theory_hits: int, weight: str) -> str:
        total_hits = theme_hits + method_hits + theory_hits
        if total_hits >= 6 and weight == "high":
            return "HIGH"
        if total_hits >= 3:
            return "MEDIUM"
        if total_hits >= 1:
            return "LOW"
        return "UNCERTAIN"

    def generate_report(self, project_dir: Path) -> Path:
        """Generate classification summary report."""
        report = f"""# Classification Report

- **Total classified**: {self.stats['total']}
- **Theme coverage**: {self.stats['theme_classified']}/{self.stats['total']}
- **Method coverage**: {self.stats['method_classified']}/{self.stats['total']}
- **Theory coverage**: {self.stats['theory_classified']}/{self.stats['total']}

## Confidence Guide
- **HIGH**: 6+ keyword matches with high-weight theme
- **MEDIUM**: 3+ keyword matches
- **LOW**: 1-2 keyword matches
- **UNCERTAIN**: No keyword matches — needs manual review
"""
        filepath = project_dir / "06_analysis" / "classification_report.md"
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(report)
        self.logger.info(f"Classification report saved: {filepath}")
        return filepath

    def build_classification_matrix(
        self, records: List[Dict[str, Any]], project_dir: Path, prefix: str = ""
    ) -> Path:
        """Build Excel with theme/method/theory sheets."""
        if pd is None:
            self.logger.warning("pandas not available")
            return Path(".")

        from collections import Counter

        themes = Counter(r.get("Review_Theme", "Unclassified") for r in records)
        methods = Counter(r.get("Research_Method", "Unclear") for r in records)
        theories = Counter(r.get("Theory_Framework", "Unclear") for r in records)

        filepath = project_dir / "06_analysis" / f"{prefix}classification_matrix.xlsx"
        filepath.parent.mkdir(parents=True, exist_ok=True)

        with pd.ExcelWriter(filepath, engine="openpyxl") as writer:
            for sheet_name, counter in [("Themes", themes), ("Methods", methods), ("Theories", theories)]:
                rows = [{"Category": k, "Count": v} for k, v in counter.most_common()]
                df = pd.DataFrame(rows)
                df.to_excel(writer, sheet_name=sheet_name, index=False)

        self.logger.info(f"Classification matrix saved: {filepath}")
        return filepath
