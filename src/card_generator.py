"""
Reading card generator for Design Review Workflow.
Generates markdown reading card templates for each included paper.
"""

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional


class CardGenerator:
    """Generates markdown reading cards for literature analysis.

    Each card provides a structured template for recording:
    - Bibliographic information
    - Research focus and questions
    - Theoretical framework
    - Methodology
    - Key findings
    - Contribution to review
    - Limitations
    - Citation notes
    """

    CARD_TEMPLATE = """# Literature Card #{card_id}

## Basic Information

* **Title**: {title}
* **Authors**: {authors}
* **Year**: {year}
* **Journal**: {journal}
* **DOI**: {doi}
* **Database**: {database}
* **PDF Status**: {pdf_status}

## Research Focus

* **Research object**: {research_object}
* **Research question**:
  <!-- What question(s) does this study address? -->
* **Design field relevance**:
  <!-- How does this relate to design? Which design sub-field? -->

## Theoretical Basis

* **Theory / framework**:
  <!-- e.g., Design Thinking, Activity Theory, Constructivism... -->
* **Key concepts**:
  <!-- List and define key concepts used -->

## Methodology

* **Method**:
  <!-- e.g., Case study, Experiment, Survey, Grounded theory... -->
* **Sample / data**:
  <!-- Participants, data sources, sample size -->
* **Analysis procedure**:
  <!-- How data was analyzed -->

## Main Findings

* **Finding 1**:
* **Finding 2**:
* **Finding 3**:
* **Additional findings**:

## Contribution to Review

* **Which section can this paper support?**:
  <!-- e.g., Introduction, Methodology, Theme 2, Discussion... -->
* **Which argument can it support?**:
  <!-- What claim or thesis does this evidence back? -->
* **Is it a core paper?**: [ ] Yes  [ ] No  [ ] Maybe
* **Rating (1-5)**:

## Limitations

* **Limitations stated by authors**:
* **Limitations identified by reviewer**:
  <!-- e.g., small sample, single context, self-report bias... -->

## Citation Notes

* **Useful quotation or paraphrase**:
  > "..."

* **Citation context**:
  <!-- When and how to cite this in the review -->

## Cross-References

* **Related papers** (ID):
* **Contrasts with**:

---

*Card generated: {generated_at} | Source: {database}*
"""

    def __init__(self):
        self.logger = logging.getLogger("DesignReview.CardGenerator")

    def generate_card(
        self, record: Dict[str, Any], card_id: int = 1
    ) -> str:
        """Generate a single literature reading card.

        Args:
            record: Standardized metadata dict
            card_id: Sequential card number

        Returns:
            Markdown formatted reading card
        """
        # Determine research object from keywords/title
        research_object = self._guess_research_object(record)

        return self.CARD_TEMPLATE.format(
            card_id=card_id,
            title=record.get("title", "N/A"),
            authors=record.get("authors", "N/A"),
            year=record.get("year", "N/A"),
            journal=record.get("journal", "N/A"),
            doi=record.get("doi", "N/A"),
            database=record.get("source_database", "N/A"),
            pdf_status=record.get("open_access_status", "unknown"),
            research_object=research_object,
            generated_at=__import__("datetime").datetime.now().isoformat(),
        )

    def generate_all_cards(
        self,
        records: List[Dict[str, Any]],
        project_dir: Path,
        max_cards: int = None,
    ) -> List[Path]:
        """Generate reading cards for all records.

        Args:
            records: List of standardized metadata dicts
            project_dir: Project root directory
            max_cards: Max cards to generate (for demo mode)

        Returns:
            List of generated file paths
        """
        cards_dir = project_dir / "05_reading_cards"
        cards_dir.mkdir(parents=True, exist_ok=True)

        records_to_process = records[:max_cards] if max_cards else records
        generated_files = []

        for i, record in enumerate(records_to_process):
            card_id = i + 1
            card_content = self.generate_card(record, card_id)

            # Sanitize filename from title
            title = record.get("title", f"card_{card_id}")
            safe_name = self._make_safe_filename(title, max_len=50)

            filepath = cards_dir / f"{card_id:03d}_{safe_name}.md"
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(card_content)

            generated_files.append(filepath)

        self.logger.info(
            f"Generated {len(generated_files)} reading cards in {cards_dir}"
        )
        return generated_files

    def generate_template(self, project_dir: Path) -> Path:
        """Generate a generic reading card template (no specific paper).

        Args:
            project_dir: Project root directory

        Returns:
            Path to template file
        """
        template = self.CARD_TEMPLATE.format(
            card_id="XXX",
            title="[Paper Title]",
            authors="[Authors]",
            year="[Year]",
            journal="[Journal]",
            doi="[DOI]",
            database="[Database]",
            pdf_status="[Open Access / Paywalled]",
            research_object="[e.g., design students, professional designers, AI tools...]",
            generated_at="[Generated Date]",
        )

        filepath = project_dir / "05_reading_cards" / "card_template.md"
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(template)
        self.logger.info(f"Reading card template saved: {filepath}")
        return filepath

    def _guess_research_object(self, record: Dict[str, Any]) -> str:
        """Try to guess the research object from title, abstract, and keywords.

        Args:
            record: Metadata dict

        Returns:
            Guessed research object description
        """
        text = (
            (record.get("title") or "")
            + " "
            + (record.get("abstract") or "")
            + " "
            + (record.get("keywords") or "")
        ).lower()

        objects = []
        if any(w in text for w in ["student", "undergraduate", "graduate", "learner"]):
            objects.append("Design students")
        if any(w in text for w in ["professional", "practitioner", "designer"]):
            objects.append("Professional designers")
        if any(w in text for w in ["educator", "teacher", "instructor", "faculty"]):
            objects.append("Design educators")
        if any(w in text for w in ["tool", "software", "platform", "system"]):
            objects.append("Design tools/platforms")
        if any(w in text for w in ["process", "workflow", "methodology"]):
            objects.append("Design processes")
        if any(w in text for w in ["curriculum", "course", "program", "syllabus"]):
            objects.append("Design curriculum")
        if any(w in text for w in ["literature", "review", "bibliometric"]):
            objects.append("Literature/publications")

        return "; ".join(objects) if objects else "[To be determined]"

    @staticmethod
    def _make_safe_filename(title: str, max_len: int = 50) -> str:
        """Convert a title to a safe filename."""
        import re

        safe = title.lower().strip()
        safe = re.sub(r"[^\w\s-]", "", safe)
        safe = re.sub(r"[-\s]+", "_", safe)
        return safe[:max_len]
