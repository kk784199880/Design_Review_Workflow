"""
Literature card builder for v0.4.0 AI Reading Layer.
Generates structured reading cards in .md and .json formats.
Supports both blank template generation (prompt_export mode) and
AI-populated card creation (api / import mode).
"""

import json
import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


class LiteratureCardBuilder:
    """Builds structured literature reading cards from metadata records.

    Each card captures: metadata, research focus, theoretical basis,
    methodology, main findings, design contributions, limitations,
    relevance to review, and traceability information.
    """

    # Card fields with their types for JSON schema
    CARD_SCHEMA = {
        "literature_id": "str",
        "title": "str",
        "authors": "str",
        "year": "int_or_str",
        "journal": "str",
        "doi": "str",
        "source_database": "str",
        "citation_count": "int",
        "open_access_status": "str",
        "pdf_status": "str",
        "data_mode": "str",
        "ai_reading_mode": "str",  # full_text, abstract_only, metadata_only
        "research_object": "str",
        "research_problem": "str",
        "design_field": "str",
        "relevance_type": "str",
        "theory_framework": "str",
        "key_concepts": "str",
        "theory_usage": "str",
        "method": "str",
        "sample_data": "str",
        "analysis_procedure": "str",
        "evidence_type": "str",
        "main_findings": "list",
        "design_education_contribution": "str",
        "design_practice_contribution": "str",
        "design_methodology_contribution": "str",
        "ai_hci_creativity_contribution": "str",
        "stated_limitations": "str",
        "inferred_limitations": "str",
        "evidence_limitations": "str",
        "review_theme": "str",
        "section_support": "list",
        "core_supporting_marginal": "str",
        "confidence": "str",
        "synthesis_notes": "str",
        "source_fields_used": "list",
        "pdf_used": "bool",
        "abstract_used": "bool",
        "ai_confidence": "str",
        "needs_manual_check": "bool",
        # v0.4.5: Full-text acquisition & evidence routing
        "full_text_acquisition_status": "str",  # full_text_downloaded|full_text_url_available|abstract_only|metadata_only|inaccessible_full_text|excluded_due_to_no_evidence
        "full_text_source": "str",  # unpaywall|core|openalex|semantic_scholar|crossref|publisher|none
        "ai_reading_level": "str",  # full_text|abstract_only|metadata_only
        "evidence_use_level": "str",  # core_evidence|supporting_evidence|trend_only|metadata_only|not_for_claims
    }

    def __init__(self):
        self.logger = logging.getLogger("DesignReview.LiteratureCardBuilder")

    # ------------------------------------------------------------------
    # Card generation
    # ------------------------------------------------------------------

    def build_blank_card(
        self, record: Dict[str, Any], card_index: int
    ) -> Dict[str, Any]:
        """Build a blank card template populated with available metadata.

        Args:
            record: Standardized metadata dict from ai_reading_pool
            card_index: 1-based card number

        Returns:
            Card dict with metadata filled in, AI fields blank
        """
        literature_id = self._make_literature_id(record, card_index)

        # Determine AI reading mode
        has_abstract = bool(record.get("abstract") and len(str(record["abstract"])) >= 50)
        has_pdf = bool(record.get("pdf_url") and record.get("open_access_status") == "open")

        if has_pdf and has_abstract:
            ai_mode = "full_text"
        elif has_abstract:
            ai_mode = "abstract_only"
        else:
            ai_mode = "metadata_only"

        # Determine PDF status
        oa_status = record.get("open_access_status", "unknown")
        pdf_url = record.get("pdf_url", "")
        if oa_status == "open" and pdf_url:
            pdf_status = f"OA available: {pdf_url[:80]}..."
        elif oa_status == "open":
            pdf_status = "OA (no direct PDF URL)"
        else:
            pdf_status = f"Not OA ({oa_status})"

        card = {
            # Metadata
            "literature_id": literature_id,
            "title": record.get("title", ""),
            "authors": record.get("authors", ""),
            "year": record.get("year", ""),
            "journal": record.get("journal", ""),
            "doi": record.get("doi", ""),
            "source_database": record.get("source_database", ""),
            "citation_count": record.get("citation_count", 0),
            "open_access_status": oa_status,
            "pdf_status": pdf_status,
            "data_mode": record.get("data_mode", "REAL"),
            "ai_reading_mode": ai_mode,
            # Research Focus (to be filled by AI)
            "research_object": "",
            "research_problem": "",
            "design_field": "Design Education",
            "relevance_type": "",
            # Theoretical Basis (to be filled by AI)
            "theory_framework": record.get("Theory_Framework", ""),
            "key_concepts": "",
            "theory_usage": "",
            # Methodology (to be filled by AI)
            "method": record.get("Research_Method", ""),
            "sample_data": "",
            "analysis_procedure": "",
            "evidence_type": "",
            # Main Findings (to be filled by AI)
            "main_findings": [],
            # Design Contributions (to be filled by AI)
            "design_education_contribution": "",
            "design_practice_contribution": "",
            "design_methodology_contribution": "",
            "ai_hci_creativity_contribution": "",
            # Limitations (to be filled by AI)
            "stated_limitations": "",
            "inferred_limitations": "",
            "evidence_limitations": "",
            # Review Relevance
            "review_theme": record.get("Review_Theme", ""),
            "section_support": [],
            "core_supporting_marginal": (
                "core" if record.get("ai_reading_priority") == "priority_1_core"
                else "supporting" if record.get("ai_reading_priority") == "priority_2_supporting"
                else "marginal"
            ),
            "confidence": record.get("Classification_Confidence", "MEDIUM"),
            "synthesis_notes": "",
            # Traceability
            "source_fields_used": self._determine_source_fields(record),
            "pdf_used": False,
            "abstract_used": has_abstract,
            "ai_confidence": "",
            "needs_manual_check": ai_mode == "metadata_only",
            # v0.4.5: Full-text acquisition & evidence routing
            "full_text_acquisition_status": record.get("full_text_acquisition_status", "unchecked"),
            "full_text_source": record.get("full_text_source", "none"),
            "ai_reading_level": record.get("ai_reading_level", ai_mode),
            "evidence_use_level": self._derive_evidence_use_level(record, ai_mode),
        }

        return card

    def build_blank_cards(
        self, records: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Build blank cards for all records.

        Args:
            records: List of metadata dicts

        Returns:
            List of blank card dicts
        """
        cards = []
        for i, record in enumerate(records):
            card = self.build_blank_card(record, i + 1)
            cards.append(card)
        return cards

    def populate_card_from_ai(
        self,
        blank_card: Dict[str, Any],
        ai_output: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Populate a blank card with AI-generated content.

        Args:
            blank_card: Pre-built card with metadata
            ai_output: AI response dict with analysis fields

        Returns:
            Populated card dict
        """
        ai_fields = [
            "research_object", "research_problem", "design_field",
            "relevance_type", "theory_framework", "key_concepts",
            "theory_usage", "method", "sample_data", "analysis_procedure",
            "evidence_type", "main_findings", "design_education_contribution",
            "design_practice_contribution", "design_methodology_contribution",
            "ai_hci_creativity_contribution", "stated_limitations",
            "inferred_limitations", "evidence_limitations",
            "review_theme", "section_support", "core_supporting_marginal",
            "confidence", "synthesis_notes",
        ]

        for field in ai_fields:
            if field in ai_output:
                val = ai_output[field]
                if val is not None and val != "":
                    blank_card[field] = val

        blank_card["ai_confidence"] = ai_output.get("ai_confidence", ai_output.get("confidence", ""))
        blank_card["needs_manual_check"] = ai_output.get("needs_manual_check", False)
        blank_card["pdf_used"] = ai_output.get("pdf_used", False)

        return blank_card

    # ------------------------------------------------------------------
    # File I/O
    # ------------------------------------------------------------------

    def save_card_md(self, card: Dict[str, Any], output_dir: Path) -> Path:
        """Save a card as markdown file.

        Args:
            card: Literature card dict
            output_dir: Directory for .md cards

        Returns:
            Path to saved file
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        lid = card.get("literature_id", "unknown")
        index = lid.replace("LIT_", "") if lid.startswith("LIT_") else lid
        filename = f"literature_card_{index}.md"
        filepath = output_dir / filename

        md = self._render_card_md(card)
        filepath.write_text(md, encoding="utf-8")
        return filepath

    def save_card_json(self, card: Dict[str, Any], output_dir: Path) -> Path:
        """Save a card as JSON file.

        Args:
            card: Literature card dict
            output_dir: Directory for .json cards

        Returns:
            Path to saved file
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        lid = card.get("literature_id", "unknown")
        index = lid.replace("LIT_", "") if lid.startswith("LIT_") else lid
        filename = f"literature_card_{index}.json"
        filepath = output_dir / filename

        filepath.write_text(
            json.dumps(card, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return filepath

    def save_all_cards(
        self,
        cards: List[Dict[str, Any]],
        project_dir: Path,
    ) -> Dict[str, List[Path]]:
        """Save all cards as both .md and .json.

        Args:
            cards: List of card dicts
            project_dir: Project root directory

        Returns:
            Dict with 'md' and 'json' lists of file paths
        """
        ai_dir = project_dir / "10_ai_reading"
        md_dir = ai_dir / "reading_cards"
        json_dir = ai_dir / "reading_cards_json"

        paths = {"md": [], "json": []}

        for card in cards:
            md_path = self.save_card_md(card, md_dir)
            json_path = self.save_card_json(card, json_dir)
            paths["md"].append(md_path)
            paths["json"].append(json_path)

        self.logger.info(
            f"Saved {len(paths['md'])} MD + {len(paths['json'])} JSON cards"
        )
        return paths

    # ------------------------------------------------------------------
    # Prompt generation for AI
    # ------------------------------------------------------------------

    def build_batch_prompt(
        self, records: List[Dict[str, Any]], batch_id: int, start_index: int
    ) -> str:
        """Build a prompt requesting AI analysis of a batch of papers.

        Args:
            records: Batch of metadata records (exactly 5 papers)
            batch_id: Batch number
            start_index: Starting card index (1-based)

        Returns:
            Prompt string for Claude/DeepSeek
        """
        prompt = f"""# Batch {batch_id:03d}: Literature Card Generation for Scoping Review

You are analyzing academic papers for a SSCI/AHCI scoping review on
**"Generative AI in Design Education"**.

## Role and Context

You are performing **structured literature reading** — not summarization.
Your output will feed into evidence synthesis, theme analysis, and section drafting.
Be precise, honest about what you can determine from the provided data, and NEVER fabricate.

## CRITICAL RULES (read before proceeding)

1. **Only use information from the provided metadata** (title, abstract, keywords, journal). Do NOT call on external knowledge, training data memory, or prior familiarity with the paper.
2. **Do NOT invent or rewrite**: DOIs, authors, years, journal names, or conclusions. Copy these fields EXACTLY from the input.
3. **If the abstract is under 50 characters or missing**: set `ai_reading_mode` to `"metadata_only"`, set `confidence` to `"low"`, and set `needs_manual_check` to `true`.
4. **If you cannot determine a field from the provided evidence**: leave it as empty string `""` for string fields or empty array `[]` for list fields. For findings/limitations/contributions, mark `evidence_basis` as `"metadata_only"`.
5. **If evidence is insufficient for a confident statement**: add a `manual_check_items` entry describing what is needed.
6. **Only output papers from THIS batch**. Do NOT reference papers outside this batch.
7. **Output ONLY strict JSON** — no markdown code fences (no ```json), no explanatory text before or after, no comments.
8. **This batch must contain exactly 5 literature cards** in the `literature_cards` array.

## Papers in This Batch

"""

        for i, record in enumerate(records):
            card_index = start_index + i
            lid = self._make_literature_id(record, card_index)

            abstract = record.get("abstract", "") or ""
            abstract_len = len(str(abstract))
            if abstract_len > 2000:
                abstract = str(abstract)[:2000] + "..."

            keywords = record.get("keywords", "") or "N/A"
            review_theme = record.get("Review_Theme", "") or "Unclassified"
            research_method = record.get("Research_Method", "") or "Unspecified"
            theory_framework = record.get("Theory_Framework", "") or "Not specified"
            ai_priority = record.get("ai_reading_priority", "unspecified")
            oa_status = record.get("open_access_status", "unknown")
            pdf_url = record.get("pdf_url", "")
            reading_level = record.get("ai_reading_level", "metadata_only")
            evidence_use = record.get("evidence_use_level", "trend_only")
            acquisition_status = record.get("full_text_acquisition_status", "unchecked")

            prompt += f"""### Paper {card_index}: {lid}

| Field | Value |
|-------|-------|
| **Literature ID** | `{lid}` |
| **Title** | {record.get('title', 'N/A')} |
| **Authors** | {record.get('authors', 'N/A')} |
| **Year** | {record.get('year', 'N/A')} |
| **Journal / Venue** | {record.get('journal', 'N/A')} |
| **DOI** | {record.get('doi', 'N/A')} |
| **Source Database** | {record.get('source_database', 'N/A')} |
| **Citation Count** | {record.get('citation_count', 0)} |
| **Keywords** | {keywords} |
| **Review Theme (pre-assigned)** | {review_theme} |
| **Research Method (pre-assigned)** | {research_method} |
| **Theory / Framework (pre-assigned)** | {theory_framework} |
| **AI Reading Priority** | {ai_priority} |
| **Reading Level** | {reading_level} |
| **Evidence Use Level** | {evidence_use} |
| **Acquisition Status** | {acquisition_status} |
| **OA Status** | {oa_status} |
| **PDF URL** | {pdf_url if pdf_url else 'Not available'} |
| **Abstract** ({abstract_len} chars) | {abstract if abstract else '[NO ABSTRACT AVAILABLE — metadata_only]'} |

---

"""

        prompt += """## OUTPUT JSON SCHEMA

Your ENTIRE response must be a single JSON object. The JSON object must have exactly this structure:

```json
{
  "batch_id": "batch_001",
  "source_project": "20260627_Generative_AI_in_Design_Education",
  "reading_mode": "abstract_only_or_metadata_only",
  "literature_cards": [
    {
      "literature_id": "",
      "title": "",
      "authors": "",
      "year": "",
      "journal_or_venue": "",
      "doi": "",
      "ai_reading_mode": "abstract_only",
      "research_object": "",
      "research_problem": "",
      "design_field": "",
      "theory_framework": "",
      "key_concepts": [],
      "research_method": "",
      "sample_data": "",
      "analysis_procedure": "",
      "main_findings": [
        {
          "finding": "",
          "evidence_basis": "title/abstract/keywords/full_text",
          "confidence": "high/medium/low"
        }
      ],
      "limitations": [
        {
          "limitation": "",
          "evidence_basis": "author_stated/inferred/metadata_only",
          "confidence": "high/medium/low"
        }
      ],
      "design_research_contribution": [
        {
          "contribution": "",
          "contribution_type": "design_education/design_practice/design_methodology/AI_HCI/creativity",
          "confidence": "high/medium/low"
        }
      ],
      "review_theme": "",
      "section_support": [
        "Introduction",
        "Methodology",
        "Descriptive Overview",
        "Thematic Synthesis",
        "Research Gaps",
        "Future Research Agenda"
      ],
      "possible_claims": [
        {
          "claim": "",
          "can_support_section": "",
          "confidence": "high/medium/low"
        }
      ],
      "manual_check_items": [],
      "confidence": "high/medium/low",
      "needs_manual_check": false
    }
  ]
}
```

## Field-by-Field Instructions

### Identity fields (COPY EXACTLY from input — do not modify)
- `literature_id`: The EXACT literature_id from the input table.
- `title`: The EXACT title from the input. Do not shorten, paraphrase, or correct.
- `authors`: The EXACT author string from the input.
- `year`: The EXACT year from the input as a string.
- `journal_or_venue`: The EXACT journal/venue name from the input.
- `doi`: The EXACT DOI from the input, or empty string `""` if none provided.

### Reading mode
- `ai_reading_mode`: Use the **Reading Level** from the input table above. This is pre-determined by the system's full-text acquisition pipeline (v0.4.5). Possible values: `"full_text"` (OA PDF available), `"abstract_only"` (abstract available but no full text), `"metadata_only"` (no abstract or full text available). Do NOT override this field — copy it exactly.

### Analysis fields (derive from provided evidence only)
- `research_object`: What is being studied? (people, process, system, concept...)
- `research_problem`: What problem does this paper address? What gap motivated it?
- `design_field`: Which design field? (design_education, graphic_design, industrial_design, architectural_design, UX_design, fashion_design, general_design, etc.)
- `theory_framework`: Theory or conceptual framework the paper uses. Use the pre-assigned value if it fits the evidence; refine if abstract suggests otherwise.
- `key_concepts`: Array of key concepts and definitions. Extract from abstract and keywords. Empty array `[]` if unclear.
- `research_method`: Research method. Use the pre-assigned value if it fits; refine from abstract evidence.
- `sample_data`: Participants, sample size, data sources, or materials studied.
- `analysis_procedure`: How data was collected and analyzed.

### Findings (structured array)
Each finding is an object with:
- `finding`: A single, concise, evidence-based finding statement (one sentence).
- `evidence_basis`: `"title"`, `"abstract"`, `"keywords"`, or `"metadata_only"`.
- `confidence`: How certain you are this finding is accurate based on available evidence.

Produce 2-5 findings if the abstract is substantial. Produce 0-1 if metadata_only.
Mark low-confidence findings with `"confidence": "low"` and add corresponding entries to `manual_check_items`.

### Limitations (structured array)
- `limitation`: Description of the limitation.
- `evidence_basis`: `"author_stated"` (explicit in abstract), `"inferred"` (deduced from method/scope), or `"metadata_only"` (guessed from minimal data).
- `confidence`: Your confidence in this limitation being accurate.

Produce 1-3 limitations. For metadata_only papers, produce 0-1.

### Design research contribution (structured array)
- `contribution`: What this paper contributes.
- `contribution_type`: One of `"design_education"`, `"design_practice"`, `"design_methodology"`, `"AI_HCI"`, `"creativity"`.
- `confidence`: How certain you are this contribution is correctly attributed.

### Review mapping
- `review_theme`: Which review theme does this paper best support? Use the pre-assigned theme from the input table.
- `section_support`: Array of section names this paper can support (choose from: `"Introduction"`, `"Methodology"`, `"Descriptive Overview"`, `"Thematic Synthesis"`, `"Research Gaps"`, `"Future Research Agenda"`).

### Claims
- `possible_claims`: Array of claim objects. Each claim is a statement this paper could support in the review.
  - `claim`: The claim statement.
  - `can_support_section`: Which section of the review this claim supports.
  - `confidence`: Your confidence in this claim.

Produce 1-3 claims per paper. For metadata_only, produce 0-1.

### Quality flags
- `manual_check_items`: Array of items that a human researcher should verify. Required when:
  - Abstract is missing or too short
  - A finding, limitation, or contribution has `confidence: "low"`
  - The paper's relevance to design education is ambiguous
  - The DOI or author information seems suspicious
- `confidence`: Overall confidence in the AI reading: `"high"` (rich abstract, clear findings), `"medium"` (adequate abstract, some uncertainty), `"low"` (minimal or no abstract, mostly metadata_only).
- `needs_manual_check`: `true` if ANY of:
  - `ai_reading_mode` is `"metadata_only"`
  - Overall `confidence` is `"low"`
  - `manual_check_items` is non-empty
  - Abstract is missing or < 100 chars

## JSON FORMAT REQUIREMENTS

1. Output **ONLY** the JSON object. No markdown code fences (` ```json `), no explanations, no "Here is my response...".
2. The JSON must be valid. Use double quotes for all keys and string values.
3. `literature_id`, `title`, `authors`, `year`, `doi` must match the input EXACTLY.
4. Each batch must contain EXACTLY 5 literature cards.
5. Empty string values use `""`, not `null`.
6. Empty array values use `[]`, not `null`.
7. All string values must be properly escaped.
8. The first character of your response must be `{` and the last character must be `}`.

## Final Reminder

- You are reading **{len(records)} papers** in this batch.
- Do not skip any paper.
- Do not add papers from outside this batch.
- Do not invent references, DOIs, or findings.
- When in doubt, be conservative: mark the field empty, set confidence low, flag for manual check.
- Your output is **machine-parsed JSON** — structure and validity matter more than eloquence.
"""

        return prompt

    # ------------------------------------------------------------------
    # Markdown rendering
    # ------------------------------------------------------------------

    def _render_card_md(self, card: Dict[str, Any]) -> str:
        """Render a card as markdown."""
        lid = card.get("literature_id", "?")
        title = card.get("title", "?")
        findings = card.get("main_findings", [])
        findings_md = "\n".join(
            f"- {f}" for f in (findings if isinstance(findings, list) else [findings])
        ) if findings else "- *[To be filled]*"

        sections = card.get("section_support", [])
        sections_md = ", ".join(sections) if sections else "*[To be determined]*"

        return f"""# Literature Card: {lid}

## Metadata

| Field | Value |
|-------|-------|
| Literature ID | {lid} |
| Title | {title} |
| Authors | {card.get('authors', '')} |
| Year | {card.get('year', '')} |
| Journal / Venue | {card.get('journal', '')} |
| DOI | {card.get('doi', '')} |
| Source Database | {card.get('source_database', '')} |
| Citation Count | {card.get('citation_count', 0)} |
| OA Status | {card.get('open_access_status', '')} |
| PDF Status | {card.get('pdf_status', '')} |
| Data Mode | {card.get('data_mode', '')} |
| AI Reading Mode | {card.get('ai_reading_mode', '')} |

## Research Focus

- **Research Object**: {card.get('research_object', '') or '*[To be filled]*'}
- **Research Problem**: {card.get('research_problem', '') or '*[To be filled]*'}
- **Design Field**: {card.get('design_field', '') or '*[To be filled]*'}
- **Relevance Type**: {card.get('relevance_type', '') or '*[To be filled]*'}

## Theoretical Basis

- **Theory / Framework**: {card.get('theory_framework', '') or '*[To be filled]*'}
- **Key Concepts**: {card.get('key_concepts', '') or '*[To be filled]*'}
- **How Theory Is Used**: {card.get('theory_usage', '') or '*[To be filled]*'}

## Methodology

- **Research Method**: {card.get('method', '') or '*[To be filled]*'}
- **Data / Sample**: {card.get('sample_data', '') or '*[To be filled]*'}
- **Analysis Procedure**: {card.get('analysis_procedure', '') or '*[To be filled]*'}
- **Evidence Type**: {card.get('evidence_type', '') or '*[To be filled]*'}

## Main Findings

{findings_md}

## Design Research Contribution

- **Design Education**: {card.get('design_education_contribution', '') or '*[To be filled]*'}
- **Design Practice**: {card.get('design_practice_contribution', '') or '*[To be filled]*'}
- **Design Methodology**: {card.get('design_methodology_contribution', '') or '*[To be filled]*'}
- **AI / HCI / Creativity**: {card.get('ai_hci_creativity_contribution', '') or '*[To be filled]*'}

## Limitations

- **Stated Limitations**: {card.get('stated_limitations', '') or '*[To be filled]*'}
- **Inferred Limitations**: {card.get('inferred_limitations', '') or '*[To be filled]*'}
- **Evidence Limitations**: {card.get('evidence_limitations', '') or '*[To be filled]*'}

## Relevance to Current Review

- **Review Theme**: {card.get('review_theme', '') or '*[To be filled]*'}
- **Section Support**: {sections_md}
- **Core / Supporting / Marginal**: {card.get('core_supporting_marginal', '') or '*[To be filled]*'}
- **Confidence**: {card.get('confidence', '') or '*[To be filled]*'}
- **Notes for Synthesis**: {card.get('synthesis_notes', '') or '*[To be filled]*'}

## Traceability

- **Source Fields Used**: {', '.join(card.get('source_fields_used', [])) if card.get('source_fields_used') else '*[To be filled]*'}
- **PDF Used**: {'Yes' if card.get('pdf_used') else 'No'}
- **Abstract Used**: {'Yes' if card.get('abstract_used') else 'No'}
- **AI Confidence**: {card.get('ai_confidence', '') or '*[To be filled]*'}
- **Needs Manual Check**: {'Yes' if card.get('needs_manual_check') else 'No'}

---
*Card generated: {datetime.now().isoformat()}*
"""

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _make_literature_id(record: Dict[str, Any], index: int) -> str:
        """Generate a stable literature ID."""
        doi = record.get("doi", "")
        if doi:
            doi_suffix = re.sub(r"[^a-zA-Z0-9]", "_", doi.split("/")[-1])[:30]
            return f"LIT_{doi_suffix}"
        return f"LIT_{index:03d}"

    @staticmethod
    def _determine_source_fields(record: Dict[str, Any]) -> List[str]:
        """Determine which fields have usable data."""
        fields = []
        if record.get("title"):
            fields.append("title")
        if record.get("abstract") and len(str(record["abstract"])) >= 50:
            fields.append("abstract")
        if record.get("keywords"):
            fields.append("keywords")
        if record.get("doi"):
            fields.append("doi")
        if record.get("journal"):
            fields.append("journal")
        if record.get("citation_count"):
            fields.append("citation_count")
        return fields

    def _derive_evidence_use_level(
        self, record: Dict[str, Any], ai_mode: str
    ) -> str:
        """Derive evidence use level from acquisition status and priority (v0.4.5).

        Rules:
        - full_text + priority_1 → core_evidence
        - full_text + priority_2 → supporting_evidence
        - abstract_only + priority_1/2 → supporting_evidence
        - abstract_only + priority_3 → trend_only
        - metadata_only + priority_1/2 → trend_only
        - metadata_only + priority_3 → metadata_only
        - excluded or no usable data → not_for_claims
        """
        priority = record.get("ai_reading_priority", "priority_3_manual_check")
        acquisition = record.get("full_text_acquisition_status", "")

        if acquisition == "excluded_due_to_no_evidence":
            return "not_for_claims"

        if ai_mode == "full_text":
            if priority == "priority_1_core":
                return "core_evidence"
            elif priority == "priority_2_supporting":
                return "supporting_evidence"
            else:
                return "trend_only"
        elif ai_mode == "abstract_only":
            if priority in ("priority_1_core", "priority_2_supporting"):
                return "supporting_evidence"
            else:
                return "trend_only"
        else:  # metadata_only
            if priority in ("priority_1_core", "priority_2_supporting"):
                return "trend_only"
            else:
                return "metadata_only"
