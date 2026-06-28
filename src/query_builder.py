"""
Search query builder for Design Review Workflow.
Generates database-specific search queries from a research topic.
"""

import logging
from pathlib import Path
from typing import Dict, List, Optional


class QueryBuilder:
    """Builds search queries for multiple academic databases.

    Given a research topic, generates optimized query strings for
    OpenAlex, Crossref, Semantic Scholar, WoS, Scopus, and Google Scholar.
    """

    # Design-related expansion terms
    DESIGN_TERMS = [
        "design education",
        "design teaching",
        "design pedagogy",
        "design learning",
        "design training",
        "design curriculum",
        "design studio",
        "design workshop",
        "design instruction",
        "design didactic*",
    ]

    TECH_TERMS = [
        "generative AI",
        "AI-generated content",
        "AIGC",
        "large language model*",
        "LLM*",
        "text-to-image",
        "text-to-video",
        "image generation",
        "generative model*",
        "diffusion model*",
        "AI-assisted design",
        "machine learning design",
        "deep learning design",
        "computational design",
        "artificial intelligence",
    ]

    HCI_TERMS = [
        "human-computer interaction",
        "HCI",
        "user experience design",
        "UX design",
        "interaction design",
        "user interface design",
        "UI design",
        "participatory design",
        "co-design",
        "human-centered design",
    ]

    CREATIVITY_TERMS = [
        "creativity",
        "creative process",
        "creative thinking",
        "creative cognition",
        "design creativity",
        "creative ideation",
        "creative problem solving",
        "design thinking",
        "divergent thinking",
        "innovation",
    ]

    METHOD_TERMS = [
        "design-based research",
        "design research",
        "design methodology",
        "design science research",
        "action research",
        "case study",
        "mixed method*",
        "qualitative research",
        "quantitative research",
        "grounded theory",
    ]

    def __init__(self):
        self.logger = logging.getLogger("DesignReview.QueryBuilder")

    def build_all_queries(
        self,
        topic: str,
        time_range: Optional[Dict[str, int]] = None,
        additional_terms: Optional[List[str]] = None,
    ) -> Dict[str, str]:
        """Generate search queries for all target databases.

        Args:
            topic: Research topic (e.g. "Generative AI in Design Education")
            time_range: Dict with 'start' and 'end' year (default: 2015-2026)
            additional_terms: Optional extra search terms

        Returns:
            Dict mapping database name to query string
        """
        if time_range is None:
            time_range = {"start": 2015, "end": 2026}

        queries = {}
        core_query = self._build_core_query(topic, additional_terms)

        queries["OpenAlex"] = self._build_openalex_query(core_query, time_range)
        queries["Crossref"] = self._build_crossref_query(core_query, time_range)
        queries["Semantic_Scholar"] = self._build_semantic_scholar_query(
            core_query, time_range
        )
        queries["WoS"] = self._build_wos_query(core_query, time_range)
        queries["Scopus"] = self._build_scopus_query(core_query, time_range)
        queries["Google_Scholar"] = self._build_google_scholar_query(core_query)

        return queries

    def _build_core_query(
        self, topic: str, additional_terms: Optional[List[str]] = None
    ) -> Dict[str, List[str]]:
        """Parse topic and expand into concept groups.

        Returns:
            Dict mapping concept labels to lists of search terms
        """
        topic_lower = topic.lower()

        concept_groups = {
            "AI_Technology": [],
            "Design": [],
            "Education": [],
            "Creativity": [],
            "HCI": [],
            "Method": [],
        }

        # Detect topic components and assign relevant terms
        if any(w in topic_lower for w in ["generative", "ai", "artificial intelligence", "llm", "language model", "machine learning", "deep learning", "diffusion", "aigc"]):
            concept_groups["AI_Technology"] = self.TECH_TERMS.copy()

        if any(w in topic_lower for w in ["design"]):
            concept_groups["Design"] = self.DESIGN_TERMS.copy()

        if any(w in topic_lower for w in ["education", "teaching", "learning", "pedagogy", "curriculum", "training", "student"]):
            concept_groups["Education"] = self.DESIGN_TERMS.copy()  # Already design-focused education
            # Add broader education terms
            concept_groups["Education"].extend([
                "education",
                "teaching",
                "learning",
                "pedagogy",
                "higher education",
                "design school",
            ])

        if any(w in topic_lower for w in ["creativity", "creative", "ideation", "innovation"]):
            concept_groups["Creativity"] = self.CREATIVITY_TERMS.copy()

        if any(w in topic_lower for w in ["hci", "human-computer", "user experience", "ux", "interface", "interaction design"]):
            concept_groups["HCI"] = self.HCI_TERMS.copy()

        if any(w in topic_lower for w in ["method", "methodolog", "research design", "approach"]):
            concept_groups["Method"] = self.METHOD_TERMS.copy()

        # Add custom terms
        if additional_terms:
            concept_groups["Custom"] = additional_terms

        # Remove empty groups
        concept_groups = {k: v for k, v in concept_groups.items() if v}

        # If no concepts detected, treat the whole topic as keywords
        if not concept_groups:
            keywords = [t.strip() for t in topic.split(",")] if "," in topic else [topic]
            concept_groups["Topic"] = keywords

        return concept_groups

    def _format_group(self, terms: List[str]) -> str:
        """Format a group of terms with OR connectors."""
        if len(terms) == 1:
            return terms[0]
        return "(" + " OR ".join(f'"{t}"' for t in terms) + ")"

    def _build_openalex_query(
        self, concept_groups: Dict[str, List[str]], time_range: Dict[str, int]
    ) -> str:
        """Build OpenAlex search query.

        OpenAlex search param is limited to ~500 chars, so we use only
        the top 4-5 terms from each concept group.
        The date filter is passed separately via the 'filter' API param.
        """
        # Take only the most important terms from each group to stay under the limit
        priority_terms = {
            "AI_Technology": [
                "generative AI", "large language model", "text-to-image",
                "image generation", "diffusion model", "AI-assisted design",
                "machine learning", "deep learning", "computational design",
            ],
            "Design": [
                "design education", "design teaching", "design pedagogy",
                "design learning", "design curriculum", "design studio",
            ],
            "Education": [
                "education", "teaching", "learning", "pedagogy",
                "higher education",
            ],
        }

        groups = []
        for concept, terms in concept_groups.items():
            if concept in priority_terms:
                # Use only priority terms that overlap with detected terms
                relevant = [t for t in priority_terms[concept] if t in terms]
                if relevant:
                    groups.append(self._format_group(relevant[:6]))
                else:
                    groups.append(self._format_group(terms[:5]))
            else:
                groups.append(self._format_group(terms[:5]))

        query = " AND ".join(groups)
        if len(query) > 500:
            # Aggressive truncation: use only 2-3 terms per group
            groups = []
            for concept, terms in concept_groups.items():
                groups.append(self._format_group(terms[:3]))
            query = " AND ".join(groups)
        return query

    def _build_crossref_query(
        self, concept_groups: Dict[str, List[str]], time_range: Dict[str, int]
    ) -> str:
        """Build Crossref search query."""
        groups = []
        for concept, terms in concept_groups.items():
            groups.append(self._format_group(terms))

        query = " AND ".join(groups)
        query += f" (filter: from-pub-date:{time_range['start']}, until-pub-date:{time_range['end']})"
        return query

    def _build_semantic_scholar_query(
        self, concept_groups: Dict[str, List[str]], time_range: Dict[str, int]
    ) -> str:
        """Build Semantic Scholar search query."""
        groups = []
        for concept, terms in concept_groups.items():
            groups.append(self._format_group(terms))

        query = " AND ".join(groups)
        query += f" (year: {time_range['start']}-{time_range['end']})"
        return query

    def _build_wos_query(
        self, concept_groups: Dict[str, List[str]], time_range: Dict[str, int]
    ) -> str:
        """Build Web of Science manual search template."""
        groups = []
        for concept, terms in concept_groups.items():
            groups.append(self._format_group(terms))

        core = " AND ".join(groups)
        template = f"""# Web of Science Manual Search

## Core Collection Search
{core}

## Refine
- Timespan: {time_range['start']}-01-01 to {time_range['end']}-12-31
- Indexes: SSCI, AHCI, ESCI
- Document Types: Article, Review, Early Access
- Language: English

## WoS Advanced Search Syntax
TS=({core})

## Notes
- Paste the above into WoS Advanced Search
- Export results as BibTeX or Excel for import
"""
        return template

    def _build_scopus_query(
        self, concept_groups: Dict[str, List[str]], time_range: Dict[str, int]
    ) -> str:
        """Build Scopus manual search template."""
        groups = []
        for concept, terms in concept_groups.items():
            groups.append(self._format_group(terms))

        core = " AND ".join(groups)
        template = f"""# Scopus Manual Search

## Search String
TITLE-ABS-KEY({core})

## Refine
- Date Range: {time_range['start']} to {time_range['end']}
- Subject Area: Arts and Humanities, Social Sciences, Computer Science
- Document Type: Article, Review, Conference Paper
- Language: English
- Source Type: Journal

## Scopus Advanced Search
TITLE-ABS-KEY({core}) AND PUBYEAR > {time_range['start'] - 1} AND PUBYEAR < {time_range['end'] + 1}

## Notes
- Paste into Scopus search
- Export as CSV or RIS for import
"""
        return template

    def _build_google_scholar_query(
        self, concept_groups: Dict[str, List[str]]
    ) -> str:
        """Build Google Scholar manual search template."""
        groups = []
        for concept, terms in concept_groups.items():
            groups.append(self._format_group(terms))

        core = " AND ".join(groups)
        template = f"""# Google Scholar Manual Search

## Search String
{core}

## Tips
- Use "Publish or Perish" software for bulk export
- Manually select relevant results
- Export as BibTeX or RIS
- Note: Google Scholar has no official API

## Alternative (Publish or Perish)
1. Open Publish or Perish
2. Select "General" search
3. Keywords: {core}
4. Export → BibTeX or RIS
"""
        return template

    def save_search_strategy(
        self,
        project_dir: Path,
        queries: Dict[str, str],
        topic: str,
        review_type: str,
    ):
        """Save complete search strategy to project's search_strategy.md.

        Args:
            project_dir: Project root directory
            queries: Dict of database -> query string
            topic: Research topic
            review_type: Type of review
        """
        filepath = project_dir / "00_project_config" / "search_strategy.md"

        content = f"""# Search Strategy

## Project Information
- **Topic**: {topic}
- **Review Type**: {review_type}
- **Generated**: {Path.cwd()}

---

## Core Search Components

### Concept Groups
The search query was built from the following concept groups:

| Group | Terms |
|-------|-------|
"""
        # Identify concept groups used
        concept_groups = self._build_core_query(topic)
        for group_name, terms in concept_groups.items():
            terms_str = ", ".join(terms[:5])
            if len(terms) > 5:
                terms_str += f" ... (+{len(terms) - 5} more)"
            content += f"| {group_name} | {terms_str} |\n"

        content += "\n---\n\n## Database-Specific Queries\n\n"

        for db_name, query in queries.items():
            content += f"### {db_name}\n\n"
            if db_name in ("WoS", "Scopus", "Google_Scholar"):
                content += f"{query}\n\n---\n\n"
            else:
                content += f"```\n{query}\n```\n\n---\n\n"

        content += """## Manual Modification Area
<!-- Add, remove, or modify search terms below -->
<!-- Example:
- Add: "design cognition"
- Remove: "UX design"
- Modify: broaden date range to 2010-2026
-->

## Search Execution Log
| Database | Date Executed | Results | Notes |
|----------|--------------|---------|-------|
| | | | |
"""

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        self.logger.info(f"Search strategy saved to: {filepath}")
