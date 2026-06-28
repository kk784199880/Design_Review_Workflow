"""
Synthesis matrix builder for v0.4.0 AI Reading Layer.
Generates 7 structured synthesis matrices from literature cards.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd


class SynthesisMatrixBuilder:
    """Builds synthesis matrices from literature reading cards.

    Generates:
    - theme_synthesis_matrix.xlsx
    - method_matrix.xlsx
    - theory_framework_matrix.xlsx
    - research_gap_matrix.xlsx
    - future_agenda_matrix.xlsx
    - design_relevance_matrix.xlsx
    - evidence_index.xlsx
    """

    def __init__(self):
        self.logger = logging.getLogger("DesignReview.SynthesisMatrixBuilder")
        self.topic = "Generative AI in Design Education"

    def set_topic(self, topic: str):
        """Set the review topic for context."""
        self.topic = topic

    # ------------------------------------------------------------------
    # Matrix builders
    # ------------------------------------------------------------------

    def build_theme_synthesis(
        self, cards: List[Dict[str, Any]]
    ) -> pd.DataFrame:
        """Build theme synthesis matrix.

        Columns: Theme, Subtheme, Literature_IDs, Representative_Papers,
        Key_Arguments, Consensus, Disagreements, Evidence_Strength,
        Design_Research_Implication, Notes
        """
        themes = self._group_by_theme(cards)
        rows = []

        for theme, theme_cards in themes.items():
            subthemes = self._group_by_subtheme(theme_cards)
            for subtheme, sub_cards in subthemes.items():
                ids = [c.get("literature_id", "?") for c in sub_cards]
                representatives = [c.get("title", "")[:80] for c in sub_cards[:3]]
                key_args = [f for c in sub_cards for f in (c.get("main_findings", []) or [])]
                contributions = [
                    c.get("design_education_contribution", "")
                    for c in sub_cards
                    if c.get("design_education_contribution")
                ]

                rows.append({
                    "Theme": theme,
                    "Subtheme": subtheme or "General",
                    "Literature_IDs": "; ".join(ids),
                    "Count": len(ids),
                    "Representative_Papers": " | ".join(representatives),
                    "Key_Arguments": "; ".join(key_args[:5]) if key_args else "[needs AI analysis]",
                    "Consensus": "[needs cross-card analysis]",
                    "Disagreements": "[needs cross-card analysis]",
                    "Evidence_Strength": self._assess_evidence_strength(sub_cards),
                    "Design_Research_Implication": "; ".join(contributions[:3]) if contributions else "[needs AI analysis]",
                    "Notes": "",
                })

        return pd.DataFrame(rows)

    def build_method_matrix(
        self, cards: List[Dict[str, Any]]
    ) -> pd.DataFrame:
        """Build method matrix.

        Columns: Method_Category, Specific_Method, Literature_IDs,
        Sample_Data, Strengths, Weaknesses, Suitability_for_Design_Research, Notes
        """
        methods = self._group_by_method(cards)
        rows = []

        for method, method_cards in methods.items():
            ids = [c.get("literature_id", "?") for c in method_cards]
            samples = [
                c.get("sample_data", "") for c in method_cards
                if c.get("sample_data")
            ]
            limitations = [
                c.get("inferred_limitations", "") or c.get("stated_limitations", "")
                for c in method_cards
                if c.get("inferred_limitations") or c.get("stated_limitations")
            ]

            rows.append({
                "Method_Category": self._categorize_method(method),
                "Specific_Method": method,
                "Literature_IDs": "; ".join(ids),
                "Count": len(ids),
                "Sample_Data": " | ".join(samples[:3]) if samples else "[needs AI analysis]",
                "Strengths": "[needs AI analysis]",
                "Weaknesses": "; ".join(limitations[:3]) if limitations else "[needs AI analysis]",
                "Suitability_for_Design_Research": "[needs AI analysis]",
                "Notes": "",
            })

        return pd.DataFrame(rows)

    def build_theory_matrix(
        self, cards: List[Dict[str, Any]]
    ) -> pd.DataFrame:
        """Build theory framework matrix.

        Columns: Theory_Framework, Literature_IDs, How_It_Is_Used,
        Design_Field, Strengths, Limitations, Potential_for_Future_Review
        """
        theories = self._group_by_theory(cards)
        rows = []

        for theory, theory_cards in theories.items():
            if theory is None or (isinstance(theory, float) and pd.isna(theory)):
                continue
            if isinstance(theory, str) and not theory.strip():
                continue
            ids = [c.get("literature_id", "?") for c in theory_cards]
            usages = [
                c.get("theory_usage", "") for c in theory_cards
                if c.get("theory_usage")
            ]
            design_fields = {
                c.get("design_field", "") for c in theory_cards
                if c.get("design_field")
            }

            rows.append({
                "Theory_Framework": theory,
                "Literature_IDs": "; ".join(ids),
                "Count": len(ids),
                "How_It_Is_Used": " | ".join(usages[:3]) if usages else "[needs AI analysis]",
                "Design_Field": "; ".join(design_fields) if design_fields else "Design Education",
                "Strengths": "[needs AI analysis]",
                "Limitations": "[needs AI analysis]",
                "Potential_for_Future_Review": "[needs AI analysis]",
            })

        return pd.DataFrame(rows)

    def build_research_gap_matrix(
        self, cards: List[Dict[str, Any]]
    ) -> pd.DataFrame:
        """Build research gap matrix.

        Columns: Research_Gap, Literature_IDs, Evidence,
        Affected_Research_Area, Why_It_Matters, Future_Direction
        """
        gaps = self._collect_gaps(cards)
        rows = []

        # Predefined gap categories for the topic
        gap_categories = [
            ("Overemphasis on Tool Adoption", "Theoretical development is underdeveloped"),
            ("Limited Longitudinal Evidence", "Most studies are short-term or cross-sectional"),
            ("Insufficient Design-Specific Assessment", "Few validated assessment tools for AI-design contexts"),
            ("Lack of Culturally Diverse Studies", "Most research from Western/English-speaking contexts"),
            ("Weak Empirical Grounding", "Many conceptual/review papers without primary data"),
            ("Narrow AI Tool Focus", "Dominated by ChatGPT, few studies on other GAI tools"),
            ("Understudied Design Disciplines", "Focus on graphic/UX, less on industrial/fashion design"),
        ]

        for gap_title, gap_desc in gap_categories:
            supporting_ids = []
            for c in cards:
                limitations = (
                    (c.get("inferred_limitations", "") or "") + " " +
                    (c.get("stated_limitations", "") or "") + " " +
                    (c.get("evidence_limitations", "") or "")
                ).lower()
                if any(w in limitations for w in gap_title.lower().split()[:3]):
                    supporting_ids.append(c.get("literature_id", "?"))

            rows.append({
                "Research_Gap": gap_title,
                "Description": gap_desc,
                "Literature_IDs": "; ".join(supporting_ids[:10]) if supporting_ids else "[needs AI cross-card analysis]",
                "Evidence": "[needs AI analysis]" if not supporting_ids else "Partially supported by card data",
                "Affected_Research_Area": "Design Education Research",
                "Why_It_Matters": "[needs AI analysis]",
                "Future_Direction": "[needs AI analysis]",
            })

        return pd.DataFrame(rows)

    def build_future_agenda_matrix(
        self, cards: List[Dict[str, Any]]
    ) -> pd.DataFrame:
        """Build future research agenda matrix.

        Columns: Future_Direction, Supporting_Literature_IDs, Rationale,
        Possible_Research_Questions, Design_Research_Value, Methodological_Suggestion
        """
        directions = [
            ("From Tool Use to Design Epistemology", "Move beyond adoption studies to understand how GAI reshapes design knowledge"),
            ("From Individual Creativity to Collaborative Intelligence", "Study human-AI co-creation as a socio-technical system"),
            ("From Prompt Skills to Design Literacy", "Develop frameworks for GAI literacy in design education"),
            ("From Classroom Adoption to Curriculum Transformation", "Study systemic curriculum change, not just tool integration"),
            ("Longitudinal Studies of Learning Outcomes", "Track impact over semesters/years, not single sessions"),
            ("Cross-Cultural Comparative Studies", "Compare GAI adoption across different educational and cultural contexts"),
            ("Design-Specific Assessment Methods", "Develop assessment tools for GAI-mediated design work"),
        ]

        rows = []
        for direction_title, rationale in directions:
            supporting_ids = []
            for c in cards:
                contrib = (
                    (c.get("design_education_contribution", "") or "") + " " +
                    (c.get("ai_hci_creativity_contribution", "") or "")
                ).lower()
                if any(w in contrib for w in direction_title.lower().split()[:3]):
                    supporting_ids.append(c.get("literature_id", "?"))

            rows.append({
                "Future_Direction": direction_title,
                "Rationale": rationale,
                "Supporting_Literature_IDs": "; ".join(supporting_ids[:10]) if supporting_ids else "[needs AI cross-card analysis]",
                "Possible_Research_Questions": "[needs AI generation]",
                "Design_Research_Value": "High",
                "Methodological_Suggestion": "[needs AI generation]",
            })

        return pd.DataFrame(rows)

    def build_design_relevance_matrix(
        self, cards: List[Dict[str, Any]]
    ) -> pd.DataFrame:
        """Build design relevance matrix.

        Columns: Design_Relevance_Type, Literature_IDs, Design_Education,
        Design_Practice, Design_Methodology, AI_assisted_Design,
        Human_AI_Co_creation, Notes
        """
        relevance_types = [
            "Design Education",
            "Design Practice",
            "Design Methodology",
            "AI-assisted Design",
            "Human-AI Co-creation",
        ]

        rows = []
        for rel_type in relevance_types:
            type_cards = []
            for c in cards:
                relevance = (
                    (c.get("relevance_type", "") or "") + " " +
                    (c.get("design_field", "") or "")
                ).lower()
                if rel_type.lower().replace("-", " ").replace("_", " ") in relevance.replace("-", " ").replace("_", " "):
                    type_cards.append(c)

            if not type_cards:
                type_cards = cards  # All cards relevant to design education

            ids = [c.get("literature_id", "?") for c in type_cards[:15]]

            rows.append({
                "Design_Relevance_Type": rel_type,
                "Literature_IDs": "; ".join(ids),
                "Count": len(ids),
                "Design_Education": "[needs AI synthesis]",
                "Design_Practice": "[needs AI synthesis]",
                "Design_Methodology": "[needs AI synthesis]",
                "AI_assisted_Design": "[needs AI synthesis]",
                "Human_AI_Co_creation": "[needs AI synthesis]",
                "Notes": "",
            })

        return pd.DataFrame(rows)

    def build_evidence_index(
        self, cards: List[Dict[str, Any]]
    ) -> pd.DataFrame:
        """Build evidence index mapping claims to supporting literature.

        Columns: Claim_ID, Claim, Supporting_Literature_IDs, Evidence_Type,
        Confidence, Evidence_Use_Level, Reading_Level, Full_Text_Available,
        Claim_Strength, Can_Be_Used_In_Section, Needs_Manual_Verification
        """
        rows = []
        claim_id = 0

        for card in cards:
            lid = card.get("literature_id", "?")
            findings = card.get("main_findings", []) or []
            evidence_type = card.get("evidence_type", "unspecified")
            confidence = card.get("confidence", "medium")
            needs_check = card.get("needs_manual_check", False)
            evidence_use = card.get("evidence_use_level", "trend_only")
            reading_level = card.get("ai_reading_level", "metadata_only")
            acq_status = card.get("full_text_acquisition_status", "unchecked")
            full_text_available = (
                "Yes"
                if acq_status in ("full_text_downloaded", "full_text_url_available")
                else "No"
            )
            claim_strength = self._derive_claim_strength(
                reading_level, confidence, evidence_type
            )

            for finding in (findings if isinstance(findings, list) else [findings]):
                if not finding or finding == "[To be filled]":
                    continue
                claim_id += 1
                rows.append({
                    "Claim_ID": f"CLM_{claim_id:04d}",
                    "Claim": str(finding)[:200],
                    "Supporting_Literature_IDs": lid,
                    "Evidence_Type": evidence_type,
                    "Confidence": confidence,
                    "Evidence_Use_Level": evidence_use,
                    "Reading_Level": reading_level,
                    "Full_Text_Available": full_text_available,
                    "Claim_Strength": claim_strength,
                    "Can_Be_Used_In_Section": "[to be determined from outline]",
                    "Needs_Manual_Verification": "Yes" if needs_check else "No",
                })

        return pd.DataFrame(rows)

    @staticmethod
    def _derive_claim_strength(
        reading_level: str, confidence: str, evidence_type: str
    ) -> str:
        """Derive claim strength from reading level, confidence, and evidence type."""
        score = 0
        # Reading level weight
        if reading_level == "full_text":
            score += 3
        elif reading_level == "abstract_only":
            score += 2
        else:
            score += 1
        # Confidence weight
        if isinstance(confidence, str):
            conf_lower = confidence.lower()
            if conf_lower in ("high", "strong"):
                score += 2
            elif conf_lower == "medium":
                score += 1
        # Evidence type weight
        if isinstance(evidence_type, str):
            evt_lower = evidence_type.lower()
            if "empirical" in evt_lower or "experimental" in evt_lower:
                score += 2
            elif "qualitative" in evt_lower or "quantitative" in evt_lower:
                score += 1

        if score >= 6:
            return "strong"
        elif score >= 4:
            return "moderate"
        elif score >= 2:
            return "weak"
        else:
            return "insufficient"

    # ------------------------------------------------------------------
    # Build all matrices
    # ------------------------------------------------------------------

    def build_all(
        self, cards: List[Dict[str, Any]], output_dir: Path
    ) -> Dict[str, Path]:
        """Build all synthesis matrices and save to output directory.

        Args:
            cards: List of literature card dicts
            output_dir: Directory for matrix files

        Returns:
            Dict mapping matrix name to file path
        """
        output_dir.mkdir(parents=True, exist_ok=True)

        builders = {
            "theme_synthesis_matrix": self.build_theme_synthesis,
            "method_matrix": self.build_method_matrix,
            "theory_framework_matrix": self.build_theory_matrix,
            "research_gap_matrix": self.build_research_gap_matrix,
            "future_agenda_matrix": self.build_future_agenda_matrix,
            "design_relevance_matrix": self.build_design_relevance_matrix,
            "evidence_index": self.build_evidence_index,
        }

        paths = {}
        for name, builder in builders.items():
            df = builder(cards)
            path = output_dir / f"{name}.xlsx"
            df.to_excel(path, index=False)
            paths[name] = path
            self.logger.info(f"  {name}.xlsx: {len(df)} rows")

        return paths

    # ------------------------------------------------------------------
    # Grouping helpers
    # ------------------------------------------------------------------

    def _group_by_theme(self, cards: List[Dict[str, Any]]) -> Dict[str, List[Dict]]:
        """Group cards by review theme."""
        groups: Dict[str, List[Dict]] = {}
        for c in cards:
            theme = c.get("review_theme", "") or "Unclassified"
            if theme not in groups:
                groups[theme] = []
            groups[theme].append(c)
        return groups

    def _group_by_subtheme(self, cards: List[Dict[str, Any]]) -> Dict[str, List[Dict]]:
        """Group cards within a theme by subtheme (using design_field or key_concepts)."""
        groups: Dict[str, List[Dict]] = {}
        for c in cards:
            sub = c.get("design_field", "") or c.get("key_concepts", "") or "General"
            if sub not in groups:
                groups[sub] = []
            groups[sub].append(c)
        return groups

    def _group_by_method(self, cards: List[Dict[str, Any]]) -> Dict[str, List[Dict]]:
        """Group cards by research method."""
        groups: Dict[str, List[Dict]] = {}
        for c in cards:
            method = c.get("method", "") or "Unspecified"
            if method not in groups:
                groups[method] = []
            groups[method].append(c)
        return groups

    def _group_by_theory(self, cards: List[Dict[str, Any]]) -> Dict[str, List[Dict]]:
        """Group cards by theoretical framework."""
        groups: Dict[str, List[Dict]] = {}
        for c in cards:
            theory = c.get("theory_framework", "") or "No explicit theory"
            if theory not in groups:
                groups[theory] = []
            groups[theory].append(c)
        return groups

    def _collect_gaps(self, cards: List[Dict[str, Any]]) -> List[str]:
        """Collect all limitations as potential research gaps."""
        gaps = []
        for c in cards:
            for field in ["stated_limitations", "inferred_limitations", "evidence_limitations"]:
                val = c.get(field, "")
                if val and val.strip():
                    gaps.append(val.strip())
        return gaps

    def _assess_evidence_strength(self, cards: List[Dict[str, Any]]) -> str:
        """Assess overall evidence strength for a group of cards."""
        if not cards:
            return "None"
        high_conf = sum(1 for c in cards if (c.get("confidence") or "").lower() == "high")
        empirical = sum(1 for c in cards if (c.get("evidence_type") or "").lower() in ("empirical", "experimental", "survey", "case_study"))
        if high_conf >= len(cards) * 0.5 and empirical >= len(cards) * 0.5:
            return "Strong"
        elif empirical >= len(cards) * 0.3:
            return "Moderate"
        else:
            return "Weak"

    def _categorize_method(self, method: str) -> str:
        """Categorize a specific method into a broad category."""
        method_lower = method.lower()
        if any(w in method_lower for w in ["review", "bibliometric", "systematic", "scoping", "meta"]):
            return "Review/Synthesis"
        elif any(w in method_lower for w in ["survey", "questionnaire"]):
            return "Survey"
        elif any(w in method_lower for w in ["experiment", "quasi", "randomized"]):
            return "Experimental"
        elif any(w in method_lower for w in ["case", "case_study"]):
            return "Case Study"
        elif any(w in method_lower for w in ["interview", "focus_group", "qualitative"]):
            return "Qualitative"
        elif any(w in method_lower for w in ["mixed"]):
            return "Mixed Methods"
        elif any(w in method_lower for w in ["content", "thematic"]):
            return "Content Analysis"
        else:
            return "Other"
