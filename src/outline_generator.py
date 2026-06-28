"""
Outline generator for Design Review Workflow.
Generates structured review paper outlines in English and Chinese.
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


class OutlineGenerator:
    """Generates review paper outline templates.

    Supports multiple review types:
    - Scoping Review
    - Systematic Review
    - Bibliometric Review
    - Narrative Review
    """

    # Outline templates by review type
    OUTLINES = {
        "Scoping Review": {
            "en": {
                "title": "A Scoping Review of [Topic]: Current Evidence, Knowledge Gaps, and Future Directions",
                "sections": [
                    ("1. Introduction", [
                        "1.1 Background and rationale",
                        "1.2 Why a scoping review is needed",
                        "1.3 Review questions / objectives",
                        "1.4 Structure of this review",
                    ]),
                    ("2. Methodology", [
                        "2.1 Review design and framework (Arksey & O'Malley, 2005)",
                        "2.2 Search strategy",
                        "2.3 Inclusion and exclusion criteria",
                        "2.4 Screening and selection process",
                        "2.5 Data extraction and charting",
                        "2.6 Thematic coding and synthesis approach",
                    ]),
                    ("3. Descriptive Results", [
                        "3.1 Publication trends and temporal distribution",
                        "3.2 Journal and disciplinary distribution",
                        "3.3 Geographic distribution of research",
                        "3.4 Keyword and terminology analysis",
                        "3.5 Methodological distribution and trends",
                    ]),
                    ("4. Thematic Synthesis", [
                        "4.1 Theme 1: [Theme Name]",
                        "4.2 Theme 2: [Theme Name]",
                        "4.3 Theme 3: [Theme Name]",
                        "4.4 Theme 4: [Theme Name]",
                        "4.5 Cross-cutting observations",
                    ]),
                    ("5. Research Gaps and Limitations", [
                        "5.1 Identified knowledge gaps",
                        "5.2 Methodological limitations of existing research",
                        "5.3 Limitations of this review",
                    ]),
                    ("6. Future Research Agenda", [
                        "6.1 Priority research questions",
                        "6.2 Methodological recommendations",
                        "6.3 Implications for design practice and education",
                    ]),
                    ("7. Conclusion", [
                        "7.1 Summary of key findings",
                        "7.2 Contribution to design knowledge",
                        "7.3 Final remarks",
                    ]),
                ],
            },
            "cn": {
                "title": "[主题] 的范围综述：现有证据、知识空白与未来方向",
                "sections": [
                    ("1. 引言", [
                        "1.1 研究背景",
                        "1.2 开展范围综述的必要性",
                        "1.3 综述问题与研究目标",
                        "1.4 论文结构",
                    ]),
                    ("2. 研究方法", [
                        "2.1 综述设计（Arksey & O'Malley 框架）",
                        "2.2 检索策略",
                        "2.3 纳入与排除标准",
                        "2.4 文献筛选流程",
                        "2.5 数据提取与编码",
                        "2.6 主题聚类与综合方法",
                    ]),
                    ("3. 文献总体分布", [
                        "3.1 发表趋势与时间分布",
                        "3.2 期刊与学科分布",
                        "3.3 研究地理分布",
                        "3.4 关键词分布",
                        "3.5 研究方法分布",
                    ]),
                    ("4. 主题综合", [
                        "4.1 主题一：[名称]",
                        "4.2 主题二：[名称]",
                        "4.3 主题三：[名称]",
                        "4.4 主题四：[名称]",
                    ]),
                    ("5. 现有研究不足", [
                        "5.1 已识别的研究空白",
                        "5.2 现有研究的方法论局限",
                        "5.3 本综述的局限性",
                    ]),
                    ("6. 未来研究方向", [
                        "6.1 优先研究问题",
                        "6.2 方法论建议",
                        "6.3 对设计实践与教育的启示",
                    ]),
                    ("7. 结论", [
                        "7.1 主要发现总结",
                        "7.2 对设计领域的贡献",
                    ]),
                ],
            },
        },
        "Systematic Review": {
            "en": {
                "title": "A Systematic Review of [Topic]: Evidence Synthesis and Implications for Design",
                "sections": [
                    ("1. Introduction", [
                        "1.1 Background",
                        "1.2 Rationale",
                        "1.3 Objectives and review questions",
                    ]),
                    ("2. Methods", [
                        "2.1 Protocol and registration (PRISMA 2020)",
                        "2.2 Eligibility criteria",
                        "2.3 Information sources and search strategy",
                        "2.4 Study selection process",
                        "2.5 Data extraction",
                        "2.6 Quality assessment",
                        "2.7 Synthesis methods",
                    ]),
                    ("3. Results", [
                        "3.1 Study selection (PRISMA flow diagram)",
                        "3.2 Study characteristics",
                        "3.3 Quality assessment results",
                        "3.4 Synthesis results",
                    ]),
                    ("4. Discussion", [
                        "4.1 Summary of evidence",
                        "4.2 Limitations",
                        "4.3 Implications",
                    ]),
                    ("5. Conclusion", []),
                ],
            },
            "cn": {
                "title": "[主题] 的系统综述",
                "sections": [
                    ("1. 引言", []),
                    ("2. 方法（PRISMA 2020）", []),
                    ("3. 结果", []),
                    ("4. 讨论", []),
                    ("5. 结论", []),
                ],
            },
        },
        "Bibliometric Review": {
            "en": {
                "title": "Mapping [Topic]: A Bibliometric Analysis of Research Trends and Intellectual Structure",
                "sections": [
                    ("1. Introduction", []),
                    ("2. Data Sources and Methods", []),
                    ("3. Publication and Citation Trends", []),
                    ("4. Co-authorship and Collaboration Networks", []),
                    ("5. Keyword Co-occurrence and Thematic Evolution", []),
                    ("6. Research Fronts and Emerging Topics", []),
                    ("7. Discussion and Conclusion", []),
                ],
            },
            "cn": {
                "title": "[主题] 的文献计量分析",
                "sections": [
                    ("1. 引言", []),
                    ("2. 数据来源与方法", []),
                    ("3. 发表与引用趋势", []),
                    ("4. 合作网络分析", []),
                    ("5. 关键词共现与主题演进", []),
                    ("6. 研究前沿", []),
                    ("7. 讨论与结论", []),
                ],
            },
        },
        "Narrative Review": {
            "en": {
                "title": "[Topic]: A Critical Narrative Review",
                "sections": [
                    ("1. Introduction", []),
                    ("2. Background and Context", []),
                    ("3. Thematic Analysis", []),
                    ("4. Critical Discussion", []),
                    ("5. Future Directions", []),
                    ("6. Conclusion", []),
                ],
            },
            "cn": {
                "title": "[主题] 的叙述性综述",
                "sections": [
                    ("1. 引言", []),
                    ("2. 背景与语境", []),
                    ("3. 主题分析", []),
                    ("4. 批判性讨论", []),
                    ("5. 未来方向", []),
                    ("6. 结论", []),
                ],
            },
        },
    }

    def __init__(self):
        self.logger = logging.getLogger("DesignReview.OutlineGenerator")

    def generate_outline(
        self,
        review_type: str,
        language: str,
        topic: str,
        project_dir: Path,
    ) -> Path:
        """Generate a review outline in the specified language.

        Args:
            review_type: Type of review (Scoping Review, etc.)
            language: 'en' or 'cn'
            topic: Research topic string
            project_dir: Project root directory

        Returns:
            Path to generated outline file
        """
        outline_data = self.OUTLINES.get(review_type, self.OUTLINES["Scoping Review"])
        lang_data = outline_data.get(language, outline_data.get("en", {}))

        content = self._build_outline_md(
            title=lang_data.get("title", f"Review of {topic}"),
            sections=lang_data.get("sections", []),
            topic=topic,
            review_type=review_type,
            language=language,
        )

        # Determine filename
        if language == "cn":
            filename = "review_outline_cn.md"
        else:
            filename = "review_outline_en.md"

        filepath = project_dir / "07_writing" / filename
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        self.logger.info(f"Outline saved: {filepath}")
        return filepath

    def generate_all(
        self,
        project_config: Dict[str, Any],
        project_dir: Path,
    ) -> List[Path]:
        """Generate all requested outlines.

        Args:
            project_config: Project configuration dict
            project_dir: Project root directory

        Returns:
            List of generated file paths
        """
        generated = []
        topic = project_config.get("topic", "Untitled")
        review_type = project_config.get("review_type", "Scoping Review")

        # English outline
        if project_config.get("generate_en_template", True):
            path = self.generate_outline(review_type, "en", topic, project_dir)
            generated.append(path)

        # Chinese outline
        if project_config.get("generate_cn_template", False):
            path = self.generate_outline(review_type, "cn", topic, project_dir)
            generated.append(path)

        # Additional writing templates
        self._generate_writing_templates(project_dir, topic)

        return generated

    def _build_outline_md(
        self,
        title: str,
        sections: List,
        topic: str,
        review_type: str,
        language: str,
    ) -> str:
        """Build complete outline markdown content."""
        title_filled = title.replace("[Topic]", topic)
        title_filled = title_filled.replace("[主题]", topic)

        lines = [
            f"# {title_filled}",
            "",
            f"**Review Type**: {review_type}",
            f"**Topic**: {topic}",
            f"**Language**: {'Chinese' if language == 'cn' else 'English'}",
            f"**Generated**: {datetime.now().isoformat()}",
            "",
            "---",
            "",
            "## Outline",
            "",
        ]

        for section_title, subsections in sections:
            lines.append(f"### {section_title}")
            lines.append("")
            for sub in subsections:
                lines.append(f"  - {sub}")
            lines.append("")
            lines.append(f"<!-- Content for {section_title} -->")
            lines.append("")
            lines.append("---")
            lines.append("")

        lines.append("## References")
        lines.append("")
        lines.append("<!-- References will be added here -->")
        lines.append("")

        return "\n".join(lines)

    def _generate_writing_templates(self, project_dir: Path, topic: str):
        """Generate additional writing templates."""
        writing_dir = project_dir / "07_writing"

        # Introduction template
        intro = f"""# Introduction Template

## Project
**Topic**: {topic}

## Structure
1. **Opening hook** (1-2 paragraphs): Why this topic matters right now
2. **Background** (2-3 paragraphs): Key developments and context
3. **Problem statement**: What we don't know / What needs synthesis
4. **Review questions**:
   - RQ1: [To be defined]
   - RQ2: [To be defined]
   - RQ3: [To be defined]
5. **Significance**: Who benefits from this review
6. **Structure of the paper**: Brief roadmap

## Key References for Introduction
<!-- Add key citations here -->

## Notes
<!-- Add notes -->
"""
        with open(writing_dir / "introduction_template.md", "w", encoding="utf-8") as f:
            f.write(intro)

        # Methodology template
        method = f"""# Methodology Template

## Project
**Topic**: {topic}

## Structure
1. **Review design**: Type of review and methodological framework
2. **Search strategy**: Databases, search terms, date of search
3. **Inclusion/exclusion criteria**: With rationale
4. **Screening process**: PRISMA flow or equivalent
5. **Data extraction**: What was extracted, by whom
6. **Analysis approach**: Thematic analysis, content analysis, etc.
7. **Quality assessment**: If applicable
8. **Limitations of the method**: Honest acknowledgment

## PRISMA Checklist
<!-- [ ] Item 1, etc. -->

## Notes
<!-- Add notes -->
"""
        with open(writing_dir / "methodology_template.md", "w", encoding="utf-8") as f:
            f.write(method)

        # Research gap template
        gap = f"""# Research Gap Analysis Template

## Project
**Topic**: {topic}

## Gap Categories

### Empirical Gaps
- [ ] [Describe gap]
- [ ] [Describe gap]

### Theoretical Gaps
- [ ] [Describe gap]
- [ ] [Describe gap]

### Methodological Gaps
- [ ] [Describe gap]
- [ ] [Describe gap]

### Contextual Gaps
- [ ] Under-studied populations
- [ ] Under-studied settings
- [ ] Under-studied design disciplines

### Temporal Gaps
- [ ] Outdated evidence needing update

## Priority Ranking
1. [Most urgent gap]
2. [Second priority]
3. [Third priority]

## Future Research Agenda
| Priority | Research Question | Suggested Method | Rationale |
|----------|------------------|-----------------|-----------|
| 1 | | | |
| 2 | | | |
| 3 | | | |

## Notes
<!-- Add notes -->
"""
        with open(writing_dir / "research_gap_template.md", "w", encoding="utf-8") as f:
            f.write(gap)

        self.logger.info(f"Writing templates saved to {writing_dir}")
