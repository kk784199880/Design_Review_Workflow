"""
Audit sampler for v0.4.5.
Stratified sampling for human verification of AI reading results.

Strata:
1. All priority_1_core records — mandatory full check
2. Top 25% by citation count — high-impact papers
3. Abstract-only records with high impact potential — risk sampling
4. Low-confidence AI results — quality assurance
5. Random 10% sample — statistical coverage
"""

import logging
import random
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

import pandas as pd


class AuditSampler:
    """Generates stratified audit samples for human spot-checking.

    The audit covers ~30-45% of the AI reading pool, concentrated on
    high-risk and high-importance records. The auditor only needs to
    verify acquisition status and evidence classification — not find
    or provide full texts.
    """

    def __init__(self, project_dir: Path):
        self.project_dir = Path(project_dir)
        self.logger = logging.getLogger("DesignReview.AuditSampler")

        self.strata: Dict[str, List[Dict[str, Any]]] = {
            "stratum_1_priority_core": [],
            "stratum_2_top_citations": [],
            "stratum_3_abstract_only_risk": [],
            "stratum_4_low_confidence": [],
            "stratum_5_random": [],
        }

        self.sample: List[Dict[str, Any]] = []
        self.stats: Dict[str, Any] = {
            "total_input": 0,
            "total_sampled": 0,
            "confirmed": 0,
            "corrected": 0,
        }

    # ------------------------------------------------------------------
    # Main entry point
    # ------------------------------------------------------------------

    def run_stratified_sample(
        self,
        records: List[Dict[str, Any]],
        cards: Optional[List[Dict[str, Any]]] = None,
        audit_pct: float = 0.10,
    ) -> List[Dict[str, Any]]:
        """Generate a stratified audit sample.

        Args:
            records: Metadata records from ai_reading_pool
            cards: Literature cards (optional, for confidence data)
            audit_pct: Random sample percentage (default 10%)

        Returns:
            Deduplicated list of records to audit, with stratum labels
        """
        self.stats["total_input"] = len(records)
        cards = cards or []

        # Build card lookup by title for confidence data
        card_by_title: Dict[str, Dict] = {}
        for c in cards:
            title = (c.get("title", "") or "").strip().lower()
            if title:
                card_by_title[title] = c

        # Stratum 1: All priority_1_core (mandatory)
        self.strata["stratum_1_priority_core"] = [
            r for r in records
            if r.get("ai_reading_priority") == "priority_1_core"
        ]

        # Stratum 2: Top 25% by citation count (excluding already sampled)
        s1_titles = self._title_set(self.strata["stratum_1_priority_core"])
        by_citations = sorted(
            [r for r in records if self._get_title(r) not in s1_titles],
            key=lambda r: int(r.get("citation_count", 0) or 0),
            reverse=True,
        )
        top_n = max(1, int(len(by_citations) * 0.25))
        self.strata["stratum_2_top_citations"] = by_citations[:top_n]

        # Stratum 3: Abstract-only high-impact (risk sampling)
        s1_s2_titles = s1_titles | self._title_set(
            self.strata["stratum_2_top_citations"]
        )
        self.strata["stratum_3_abstract_only_risk"] = [
            r for r in records
            if self._get_title(r) not in s1_s2_titles
            and r.get("ai_reading_level") == "abstract_only"
            and (
                r.get("ai_reading_priority") in ("priority_1_core", "priority_2_supporting")
                or int(r.get("citation_count", 0) or 0) >= 10
            )
        ]

        # Stratum 4: Low-confidence records
        s1_s2_s3_titles = s1_s2_titles | self._title_set(
            self.strata["stratum_3_abstract_only_risk"]
        )
        self.strata["stratum_4_low_confidence"] = []
        for r in records:
            if self._get_title(r) in s1_s2_s3_titles:
                continue
            title_key = (r.get("title", "") or "").strip().lower()
            card = card_by_title.get(title_key, {})
            if (
                card.get("ai_confidence") == "low"
                or card.get("needs_manual_check") is True
                or r.get("ai_reading_quality_score", 10) is not None
                and int(r.get("ai_reading_quality_score", 10) or 10) <= 3
            ):
                self.strata["stratum_4_low_confidence"].append(r)

        # Stratum 5: Random sample (default 10%)
        s1_s2_s3_s4_titles = (
            s1_s2_s3_titles | self._title_set(self.strata["stratum_4_low_confidence"])
        )
        remaining = [
            r for r in records if self._get_title(r) not in s1_s2_s3_s4_titles
        ]
        random_n = max(1, int(len(remaining) * audit_pct))
        random.seed(42)  # Reproducible
        self.strata["stratum_5_random"] = random.sample(
            remaining, min(random_n, len(remaining))
        )

        # Merge and deduplicate
        seen: Set[str] = set()
        self.sample = []
        for stratum_name in [
            "stratum_1_priority_core",
            "stratum_2_top_citations",
            "stratum_3_abstract_only_risk",
            "stratum_4_low_confidence",
            "stratum_5_random",
        ]:
            for r in self.strata[stratum_name]:
                title_key = self._get_title(r)
                if title_key not in seen:
                    seen.add(title_key)
                    r_with_stratum = dict(r)
                    r_with_stratum["audit_stratum"] = stratum_name
                    self.sample.append(r_with_stratum)

        self.stats["total_sampled"] = len(self.sample)
        self.logger.info(
            f"Audit sample: {self.stats['total_sampled']}/{self.stats['total_input']} "
            f"({self.stats['total_sampled'] / max(self.stats['total_input'], 1) * 100:.1f}%)"
        )
        for name, stratum in self.strata.items():
            self.logger.info(f"  {name}: {len(stratum)}")

        return self.sample

    # ------------------------------------------------------------------
    # Audit brief generation
    # ------------------------------------------------------------------

    def generate_audit_brief(self) -> str:
        """Generate a Markdown audit brief with check instructions per paper."""
        if not self.sample:
            return "无抽样数据。请先运行 `run_stratified_sample()`。"

        lines = [
            "# 抽样审计简报",
            "",
            f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"抽样总数：{self.stats['total_sampled']}/{self.stats['total_input']}",
            "",
            "## 各层抽样数量",
            "",
        ]

        stratum_labels = {
            "stratum_1_priority_core": "第1层：核心证据（全部）",
            "stratum_2_top_citations": "第2层：高被引文献（前25%）",
            "stratum_3_abstract_only_risk": "第3层：仅摘要高风险文献",
            "stratum_4_low_confidence": "第4层：低置信度文献",
            "stratum_5_random": "第5层：随机抽样（10%）",
        }

        for key, label in stratum_labels.items():
            count = len(self.strata.get(key, []))
            lines.append(f"- {label}：{count} 篇")

        lines.extend([
            "",
            "## 审计要点",
            "",
            "对每篇抽样文献，请检查以下内容：",
            "",
            "1. **全文获取状态**：系统判定的获取状态是否正确？",
            "   - 若实际存在合法OA全文但系统未发现，记录URL",
            "2. **阅读级别**：`ai_reading_level` 是否正确？",
            "   - full_text / abstract_only / metadata_only",
            "3. **证据使用级别**：`evidence_use_level` 是否合理？",
            "   - core_evidence / supporting_evidence / trend_only / metadata_only / not_for_claims",
            "4. **不应做的事**：",
            "   - ❌ 不要上传付费数据库下载的PDF",
            "   - ❌ 不要使用 Sci-Hub 或其他非法渠道",
            "   - ❌ 不要模拟登录批量下载",
            "",
            "## 抽样文献清单",
            "",
            "| # | 题名 | 年份 | 获取状态 | 阅读级别 | 证据级别 | 分层 |",
            "|---|------|------|----------|----------|----------|------|",
        ])

        for i, r in enumerate(self.sample, 1):
            title = str(r.get("title", ""))[:60]
            year = r.get("year", "")
            status = r.get("full_text_acquisition_status", "unchecked")
            reading = r.get("ai_reading_level", "")
            evidence = r.get("evidence_use_level", "")
            stratum_short = {
                "stratum_1_priority_core": "核心",
                "stratum_2_top_citations": "高被引",
                "stratum_3_abstract_only_risk": "摘要风险",
                "stratum_4_low_confidence": "低置信",
                "stratum_5_random": "随机",
            }.get(r.get("audit_stratum", ""), "")

            lines.append(
                f"| {i} | {title} | {year} | {status} | {reading} | {evidence} | {stratum_short} |"
            )

        return "\n".join(lines)

    def save_audit_brief(self, output_path: Optional[Path] = None) -> Path:
        """Save audit brief as Markdown file."""
        if output_path is None:
            output_path = (
                self.project_dir / "10_ai_reading" / "audit_brief.md"
            )
        output_path.parent.mkdir(parents=True, exist_ok=True)
        brief = self.generate_audit_brief()
        output_path.write_text(brief, encoding="utf-8")
        self.logger.info(f"Audit brief saved to {output_path}")
        return output_path

    # ------------------------------------------------------------------
    # Audit result recording
    # ------------------------------------------------------------------

    def record_audit_result(
        self, results: List[Dict[str, Any]]
    ) -> pd.DataFrame:
        """Record audit results and write audit_results.xlsx.

        Args:
            results: List of dicts with title, auditor_decision, notes

        Returns:
            DataFrame with audit results
        """
        rows = []
        for r in results:
            title = r.get("title", "")
            record = self._find_record(title)
            rows.append({
                "题名": title,
                "年份": record.get("year", ""),
                "DOI": record.get("doi", ""),
                "系统判定获取状态": record.get("full_text_acquisition_status", ""),
                "系统判定来源": record.get("full_text_source", ""),
                "系统判定阅读级别": record.get("ai_reading_level", ""),
                "系统判定证据级别": record.get("evidence_use_level", ""),
                "审计分层": record.get("audit_stratum", ""),
                "审计决定": r.get("auditor_decision", ""),
                "审计备注": r.get("notes", ""),
                "审计时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            })

        self.stats["confirmed"] = sum(
            1 for r in rows if r["审计决定"] == "confirmed"
        )
        self.stats["corrected"] = sum(
            1 for r in rows if r["审计决定"] == "corrected"
        )

        df = pd.DataFrame(rows)
        output_path = (
            self.project_dir / "10_ai_reading" / "audit_results.xlsx"
        )
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_excel(output_path, index=False)
        self.logger.info(
            f"Audit results saved: {self.stats['confirmed']} confirmed, "
            f"{self.stats['corrected']} corrected"
        )
        return df

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _get_title(record: Dict[str, Any]) -> str:
        return (record.get("title", "") or "").strip().lower()

    @staticmethod
    def _title_set(records: List[Dict[str, Any]]) -> Set[str]:
        return {AuditSampler._get_title(r) for r in records}

    def _find_record(self, title: str) -> Dict[str, Any]:
        title_key = (title or "").strip().lower()
        for r in self.sample:
            if self._get_title(r) == title_key:
                return r
        return {}
