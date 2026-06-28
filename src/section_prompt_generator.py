"""
Section prompt generator for v0.4.0 AI Reading Layer.
Generates structured writing prompts for each section of the review paper.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


class SectionPromptGenerator:
    """Generates section-specific writing prompts for the review paper.

    Each prompt specifies:
    - Section goal
    - Allowed literature IDs
    - Required evidence claims
    - Writing style (SSCI/AHCI)
    - Anti-hallucination rules
    """

    SECTION_CONFIGS = {
        "01_introduction": {
            "title": "Introduction",
            "goal": "Establish the research context, identify the gap, and state the review questions. Set up why this scoping review is needed now.",
            "style": "Broad to narrow. Start with the significance of GAI in design, narrow to the specific gap in systematic understanding. End with clear research questions.",
        },
        "02_methodology": {
            "title": "Methodology",
            "goal": "Describe the scoping review methodology following Arksey & O'Malley framework with PRISMA-ScR reporting standards.",
            "style": "Methodical and transparent. Enable replication. Include search strategy, screening criteria, and synthesis approach.",
        },
        "03_descriptive_results": {
            "title": "Descriptive Overview",
            "goal": "Present the descriptive statistics of the literature pool: publication trends, journal distribution, geographic spread, methodological distribution.",
            "style": "Data-driven with tables and figures. Let the numbers tell the story of the field's evolution.",
        },
        "04_thematic_synthesis": {
            "title": "Thematic Synthesis",
            "goal": "Synthesize findings across the five identified themes. Move beyond serial summary to identify patterns, consensus, and tensions.",
            "style": "Integrative and critical. Compare and contrast studies. Identify what we know, what we partially know, and where evidence is thin.",
        },
        "05_research_gaps": {
            "title": "Research Gaps",
            "goal": "Identify and analyze gaps in the existing literature. Distinguish between gaps due to lack of research and those due to methodological limitations.",
            "style": "Critical but constructive. Frame gaps as opportunities for the field to develop.",
        },
        "06_future_agenda": {
            "title": "Future Research Agenda",
            "goal": "Propose a structured future research agenda based on identified gaps. Provide concrete research questions and methodological suggestions.",
            "style": "Forward-looking and actionable. Each direction should be clearly linked to a gap identified in Section 5.",
        },
        "07_conclusion": {
            "title": "Conclusion",
            "goal": "Summarize key findings, state the contribution to design knowledge, acknowledge limitations, and close with implications.",
            "style": "Concise and impactful. No new information. Synthesize the review's main messages.",
        },
    }

    def __init__(self):
        self.logger = logging.getLogger("DesignReview.SectionPromptGenerator")
        self.topic = "Generative AI in Design Education"
        self.review_type = "Scoping Review"

    def set_context(self, topic: str, review_type: str = "Scoping Review"):
        """Set review context."""
        self.topic = topic
        self.review_type = review_type

    # ------------------------------------------------------------------
    # Prompt generation
    # ------------------------------------------------------------------

    def generate_section_prompt(
        self,
        section_key: str,
        section_config: Dict[str, str],
        literature_ids: List[str],
        evidence_claims: List[Dict[str, str]],
        cards: List[Dict[str, Any]],
    ) -> str:
        """Generate a writing prompt for one section.

        Args:
            section_key: Section key (e.g., '01_introduction')
            section_config: Section config dict
            literature_ids: Allowed literature IDs
            evidence_claims: Evidence claims for this section
            cards: All literature cards

        Returns:
            Prompt string
        """
        # Build literature summary for this section
        lit_summary = self._build_literature_summary(literature_ids, cards)

        # Build evidence claims summary
        claims_summary = ""
        for c in evidence_claims[:10]:
            claims_summary += f"- [{c.get('claim_id', '?')}] {c.get('claim', '')}\n"

        prompt = f"""# Writing Prompt: {section_config['title']}

## Section Goal

{section_config['goal']}

## Writing Style

{section_config['style']}

## Allowed Literature (MUST use ONLY these)

{lit_summary}

## Evidence Claims to Reference

{claims_summary if claims_summary else 'No pre-identified claims. Use allowed literature to build arguments.'}

## CRITICAL RULES

1. **ONLY cite literature from the Allowed Literature list above.**
2. **Do NOT invent or fabricate any literature, DOI, author name, year, or finding.**
3. **If you are uncertain about any statement, mark it with [needs manual verification].**
4. **Use SSCI/AHCI academic review paper style: critical, integrative, evidence-based.**
5. **Synthesize across papers — do NOT write serial one-paper-after-another summaries.**
6. **Cite using (Author, Year) format.**
7. **If evidence is insufficient for a claim, explicitly state this rather than overstating.**
8. **Use hedging language appropriately: "suggests," "indicates," "appears to," rather than "proves."**

## Output

Write the complete section in markdown format, with appropriate subsection headings.
Target length: {self._get_target_length(section_key)} words.

Begin your response with: ## {section_config['title']}
"""

        return prompt

    def generate_all_prompts(
        self,
        outline: Dict[str, Any],
        evidence_map: List[Dict[str, Any]],
        cards: List[Dict[str, Any]],
        output_dir: Path,
    ) -> Dict[str, Path]:
        """Generate all section writing prompts.

        Args:
            outline: Outline dict with section literature IDs
            evidence_map: Evidence map rows
            cards: All literature cards
            output_dir: Output directory

        Returns:
            Dict mapping section key to prompt file path
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        paths = {}

        for section_key, config in self.SECTION_CONFIGS.items():
            # Get literature IDs for this section
            lit_ids = self._get_section_lit_ids(section_key, outline, evidence_map)

            # Get evidence claims
            claims = self._get_section_claims(section_key, evidence_map)

            # Generate prompt
            prompt = self.generate_section_prompt(
                section_key, config, lit_ids, claims, cards
            )

            # Save
            path = output_dir / f"{section_key}_prompt.md"
            path.write_text(prompt, encoding="utf-8")
            paths[section_key] = path
            self.logger.info(f"  Prompt: {path.name} ({len(lit_ids)} lit IDs, {len(claims)} claims)")

        return paths

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _build_literature_summary(
        self, literature_ids: List[str], cards: List[Dict[str, Any]]
    ) -> str:
        """Build a summary of allowed literature for a section."""
        if not literature_ids:
            return "[No specific literature assigned — use cards from related themes]"

        lines = []
        card_map = {c.get("literature_id", ""): c for c in cards}

        for lid in literature_ids[:20]:
            card = card_map.get(lid)
            if not card:
                continue
            authors = card.get("authors", "")
            first_author = authors.split(",")[0].strip() if authors else "Unknown"
            year = card.get("year", "?")
            title = card.get("title", "")[:100]
            key_finding = ""
            findings = card.get("main_findings", [])
            if findings and isinstance(findings, list) and len(findings) > 0:
                key_finding = str(findings[0])[:150]

            lines.append(
                f"- **{lid}**: {first_author} ({year}). {title}."
            )
            if key_finding:
                lines.append(f"  Key finding: {key_finding}")

        if not lines:
            return "[No literature matched — expand search or recheck section assignment]"

        return "\n".join(lines)

    def _get_section_lit_ids(
        self,
        section_key: str,
        outline: Dict[str, Any],
        evidence_map: List[Dict[str, Any]],
    ) -> List[str]:
        """Get literature IDs for a section from the outline."""
        # Parse section number from key (e.g., '04_thematic_synthesis' -> '4')
        section_num = section_key.split("_")[0].lstrip("0")
        if section_num == "0":
            section_num = section_key.split("_")[0]

        # Collect from outline
        ids = set()
        for section_title, subsections in outline.get("sections", []):
            for sub_key, sub_desc, lit_ids in subsections:
                # Check if this subsection belongs to our section
                if sub_key.startswith(f"{section_num}."):
                    ids.update(lit_ids)

        # Also check evidence map
        for row in evidence_map:
            sec = row.get("Section", "")
            if sec.startswith(f"{section_num}."):
                ids_str = row.get("Supporting_Literature_IDs", "")
                if ids_str and ids_str != "Evidence insufficient":
                    for lid in ids_str.split("; "):
                        if lid.strip():
                            ids.add(lid.strip())

        return sorted(ids)

    def _get_section_claims(
        self, section_key: str, evidence_map: List[Dict[str, Any]]
    ) -> List[Dict[str, str]]:
        """Get evidence claims for a section."""
        section_num = section_key.split("_")[0].lstrip("0")
        claims = []
        for row in evidence_map:
            sec = row.get("Can_Be_Used_In_Section", "") or row.get("Section", "")
            if str(section_num) in str(sec):
                claims.append({
                    "claim_id": row.get("Claim_ID", "?"),
                    "claim": row.get("Claim", ""),
                })
        return claims

    @staticmethod
    def _get_target_length(section_key: str) -> int:
        """Estimate target word count for a section."""
        lengths = {
            "01_introduction": 1500,
            "02_methodology": 1200,
            "03_descriptive_results": 2000,
            "04_thematic_synthesis": 4000,
            "05_research_gaps": 1500,
            "06_future_agenda": 1500,
            "07_conclusion": 800,
        }
        return lengths.get(section_key, 1500)
