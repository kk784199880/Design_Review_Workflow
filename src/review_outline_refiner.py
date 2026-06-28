"""
Review outline refiner for v0.4.0 AI Reading Layer.
Generates evidence-based revised outline with literature ID support.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd


class ReviewOutlineRefiner:
    """Refines review outline based on AI reading results and evidence mapping.

    Generates:
    - revised_review_outline_en.md
    - revised_review_outline_cn.md
    - section_evidence_map.xlsx
    """

    # Evidence-based outline structure for "Generative AI in Design Education"
    DEFAULT_OUTLINE_EN = {
        "title": "Generative AI in Design Education: A Scoping Review of Current Evidence, Knowledge Gaps, and Future Directions",
        "sections": [
            ("1. Introduction", [
                ("1.1 Background and rationale", "The rapid emergence of generative AI tools and their impact on design education", []),
                ("1.2 Generative AI as an emerging issue in design education", "Positioning GAI within the broader design education discourse", []),
                ("1.3 Research gap", "Lack of systematic synthesis on GAI in design education", []),
                ("1.4 Review questions", "RQ1-RQ4: adoption, pedagogy, co-creation, assessment", []),
                ("1.5 Contribution of this review", "First scoping review of GAI in design education", []),
            ]),
            ("2. Methodology", [
                ("2.1 Review design", "Scoping review following Arksey & O'Malley framework", []),
                ("2.2 Search strategy", "Databases, search terms, PRISMA flow", []),
                ("2.3 Inclusion and exclusion criteria", "Year range, language, document type criteria", []),
                ("2.4 Screening and quality assessment", "Multi-stage screening, quality scoring", []),
                ("2.5 Data extraction and synthesis", "Reading cards, thematic synthesis approach", []),
            ]),
            ("3. Descriptive Overview", [
                ("3.1 Publication trends", "Yearly distribution, growth patterns", []),
                ("3.2 Source and journal distribution", "Key journals, disciplinary spread", []),
                ("3.3 Research contexts", "Geographic and institutional distribution", []),
                ("3.4 Methodological distribution", "Methods used across studies", []),
            ]),
            ("4. Thematic Synthesis", [
                ("4.1 Generative AI as an ideation and creativity support tool", "How GAI supports creative processes in design", []),
                ("4.2 Generative AI in design studio pedagogy", "Integration into studio-based teaching", []),
                ("4.3 Human-AI co-creation and design process transformation", "Changes to design processes and workflows", []),
                ("4.4 Assessment, authorship, and ethical challenges", "New challenges for design assessment", []),
                ("4.5 Emerging methodological shifts in design research", "How GAI is changing design research methods", []),
            ]),
            ("5. Research Gaps", [
                ("5.1 Overemphasis on tool adoption and underdeveloped theory", "Lack of theoretical grounding", []),
                ("5.2 Limited longitudinal and empirical evidence", "Short-term studies dominate", []),
                ("5.3 Insufficient attention to design-specific assessment", "Assessment tools not adapted for GAI", []),
                ("5.4 Lack of culturally diverse and cross-institutional studies", "Western-centric research bias", []),
            ]),
            ("6. Future Research Agenda", [
                ("6.1 From tool use to design epistemology", "Understanding how GAI reshapes design knowledge", []),
                ("6.2 From individual creativity to collaborative intelligence", "Human-AI collaboration as a system", []),
                ("6.3 From prompt skills to design literacy", "Developing GAI literacy frameworks", []),
                ("6.4 From classroom adoption to curriculum transformation", "Systemic change in design education", []),
            ]),
            ("7. Conclusion", [
                ("7.1 Summary of key findings", "Synthesis of review findings", []),
                ("7.2 Implications for design education", "Practical and theoretical implications", []),
                ("7.3 Limitations of this review", "Review limitations and caveats", []),
                ("7.4 Final remarks", "Closing statement", []),
            ]),
        ],
    }

    DEFAULT_OUTLINE_CN = {
        "title": "设计教育中的生成式人工智能：范围综述——现有证据、知识空白与未来方向",
        "sections": [
            ("1. 引言", [
                ("1.1 研究背景", "生成式人工智能的快速崛起及其对设计教育的影响", []),
                ("1.2 生成式人工智能在设计教育中的定位", "将GAI置于设计教育话语中", []),
                ("1.3 研究空白", "缺乏关于GAI与设计教育的系统性综述", []),
                ("1.4 综述问题", "RQ1-RQ4：应用、教学法、人机共创、评估", []),
                ("1.5 综述贡献", "设计教育领域首个GAI范围综述", []),
            ]),
            ("2. 研究方法", [
                ("2.1 综述设计", "基于Arksey & O'Malley框架的范围综述", []),
                ("2.2 检索策略", "数据库、检索词、PRISMA流程图", []),
                ("2.3 纳入与排除标准", "时间范围、语言、文献类型", []),
                ("2.4 文献筛选与质量评估", "多阶段筛选、质量评分体系", []),
                ("2.5 数据提取与综合", "文献卡片、主题综合方法", []),
            ]),
            ("3. 文献总体分布", [
                ("3.1 发表趋势", "年度分布、增长模式", []),
                ("3.2 期刊与学科分布", "核心期刊、学科分布", []),
                ("3.3 研究场景分布", "地理与机构分布", []),
                ("3.4 研究方法分布", "各研究使用的方法", []),
            ]),
            ("4. 主题综合", [
                ("4.1 生成式人工智能作为创意构思工具", "GAI如何支持设计创意过程", []),
                ("4.2 生成式人工智能与设计工作室教学法", "融入工作室教学", []),
                ("4.3 人机共创与设计流程变革", "设计流程与工作方式的变化", []),
                ("4.4 评估、作者身份与伦理挑战", "设计评估面临的新挑战", []),
                ("4.5 设计研究方法论的新兴转变", "GAI如何改变设计研究方法", []),
            ]),
            ("5. 现有研究不足", [
                ("5.1 过度关注工具采纳、理论发展不足", "缺乏理论支撑", []),
                ("5.2 纵向与实证证据有限", "短期研究占主导", []),
                ("5.3 缺乏设计特异性评估工具", "评估工具未适配GAI情境", []),
                ("5.4 缺乏跨文化与跨机构研究", "西方中心的研究视角", []),
            ]),
            ("6. 未来研究方向", [
                ("6.1 从工具使用到设计认识论", "理解GAI如何重塑设计知识", []),
                ("6.2 从个体创造到协同智能", "人机共创作为一个社会技术系统", []),
                ("6.3 从提示技能到设计素养", "发展GAI素养框架", []),
                ("6.4 从课堂采纳到课程变革", "设计教育的系统性变革", []),
            ]),
            ("7. 结论", [
                ("7.1 主要发现总结", "综述发现综合", []),
                ("7.2 对设计教育的启示", "实践与理论启示", []),
                ("7.3 综述局限性", "本综述的局限与说明", []),
                ("7.4 结语", "总结陈述", []),
            ]),
        ],
    }

    def __init__(self):
        self.logger = logging.getLogger("DesignReview.ReviewOutlineRefiner")
        self.topic = "Generative AI in Design Education"
        self.review_type = "Scoping Review"

    def set_context(self, topic: str, review_type: str = "Scoping Review"):
        """Set review context."""
        self.topic = topic
        self.review_type = review_type

    # ------------------------------------------------------------------
    # Literature ID assignment
    # ------------------------------------------------------------------

    def assign_literature_to_sections(
        self, outline: Dict[str, Any], cards: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Assign supporting literature IDs to each section based on card data.

        Args:
            outline: Outline dict with sections
            cards: List of literature card dicts

        Returns:
            Outline with literature IDs populated
        """
        # Build keyword index from cards for matching
        for section_key, subsections in outline["sections"]:
            for sub_key, sub_desc, _ in subsections:
                matching_ids = self._find_supporting_cards(sub_key, sub_desc, cards)
                # Mutate the list in place
                for i, (sk, sd, sids) in enumerate(subsections):
                    if sk == sub_key:
                        subsections[i] = (sk, sd, matching_ids)
                        break

        return outline

    def _find_supporting_cards(
        self, section_title: str, section_desc: str, cards: List[Dict[str, Any]]
    ) -> List[str]:
        """Find cards that support a given section."""
        keywords = (section_title + " " + section_desc).lower()
        keyword_set = set(keywords.split())

        matching = []
        for card in cards:
            card_text = (
                (card.get("review_theme", "") or "") + " " +
                (card.get("research_object", "") or "") + " " +
                (card.get("research_problem", "") or "") + " " +
                (card.get("design_field", "") or "") + " " +
                " ".join(card.get("main_findings", []) or []) + " " +
                " ".join(card.get("section_support", []) or [])
            ).lower()

            # Check keyword overlap
            if any(kw in card_text for kw in keyword_set if len(kw) > 3):
                matching.append(card.get("literature_id", "?"))

        return matching[:10]  # Top 10 per section

    # ------------------------------------------------------------------
    # Outline generation
    # ------------------------------------------------------------------

    def generate_outline_en(
        self, cards: List[Dict[str, Any]], output_dir: Path
    ) -> Path:
        """Generate English revised outline with literature support.

        Args:
            cards: Literature card dicts
            output_dir: Output directory

        Returns:
            Path to saved outline file
        """
        outline = self.DEFAULT_OUTLINE_EN.copy()
        outline = self.assign_literature_to_sections(outline, cards)

        md = self._render_outline(outline, "en")
        output_dir.mkdir(parents=True, exist_ok=True)
        path = output_dir / "revised_review_outline_en.md"
        path.write_text(md, encoding="utf-8")
        self.logger.info(f"English outline saved: {path}")
        return path

    def generate_outline_cn(
        self, cards: List[Dict[str, Any]], output_dir: Path
    ) -> Path:
        """Generate Chinese revised outline with literature support."""
        outline = self.DEFAULT_OUTLINE_CN.copy()
        outline = self.assign_literature_to_sections(outline, cards)

        md = self._render_outline(outline, "cn")
        output_dir.mkdir(parents=True, exist_ok=True)
        path = output_dir / "revised_review_outline_cn.md"
        path.write_text(md, encoding="utf-8")
        self.logger.info(f"Chinese outline saved: {path}")
        return path

    def generate_section_evidence_map(
        self, cards: List[Dict[str, Any]], output_dir: Path
    ) -> Path:
        """Generate section evidence map XLSX.

        Maps each section to its supporting literature IDs, evidence strength,
        and notes on sufficiency.
        """
        outline = self.DEFAULT_OUTLINE_EN.copy()
        outline = self.assign_literature_to_sections(outline, cards)

        rows = []
        for section_key, subsections in outline["sections"]:
            for sub_key, sub_desc, lit_ids in subsections:
                evidence = "Sufficient" if len(lit_ids) >= 5 else (
                    "Adequate" if len(lit_ids) >= 3 else (
                        "Insufficient" if len(lit_ids) == 0 else "Marginal"
                    )
                )
                rows.append({
                    "Section": sub_key,
                    "Title": sub_desc,
                    "Parent_Section": section_key,
                    "Supporting_Literature_IDs": "; ".join(lit_ids) if lit_ids else "Evidence insufficient",
                    "Count": len(lit_ids),
                    "Evidence_Status": evidence,
                    "Needs_Manual_Check": "Yes" if evidence in ("Insufficient", "Marginal") else "No",
                })

        output_dir.mkdir(parents=True, exist_ok=True)
        path = output_dir / "section_evidence_map.xlsx"
        pd.DataFrame(rows).to_excel(path, index=False)
        self.logger.info(f"Section evidence map saved: {path}")
        return path

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------

    def _render_outline(self, outline: Dict[str, Any], lang: str) -> str:
        """Render outline as markdown."""
        lines = [
            f"# {outline['title']}",
            "",
            f"**Review Type**: {self.review_type}",
            f"**Topic**: {self.topic}",
            f"**Language**: {'Chinese' if lang == 'cn' else 'English'}",
            f"**Generated**: {datetime.now().isoformat()}",
            "",
            "---",
            "",
            "## Outline",
            "",
        ]

        for section_key, subsections in outline["sections"]:
            lines.append(f"### {section_key}")
            lines.append("")
            for sub_key, sub_desc, lit_ids in subsections:
                ids_str = ", ".join(lit_ids) if lit_ids else "Evidence insufficient"
                lines.append(f"- **{sub_key}** — {sub_desc}")
                lines.append(f"  - Supporting literature: {ids_str}")
            lines.append("")
            lines.append(f"<!-- Content for {section_key}: Synthesize the above literature -->")
            lines.append("")
            lines.append("---")
            lines.append("")

        lines.append("## References")
        lines.append("")
        lines.append("<!-- Full reference list will be compiled from literature cards -->")
        lines.append("")

        return "\n".join(lines)
