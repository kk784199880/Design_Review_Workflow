"""
AI interface module for Design Review Workflow.
Provides a unified interface to multiple LLM providers.
When no API key is available, exports prompts as markdown files.
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional


class AIInterface:
    """Unified interface for AI-assisted literature review tasks.

    Supported backends:
    - Claude API (Anthropic)
    - DeepSeek API
    - OpenAI-compatible API
    - Local prompt export (no API key needed)
    """

    BACKENDS = ["claude", "deepseek", "openai", "local"]

    def __init__(self, config=None):
        """Initialize AI interface.

        Args:
            config: ConfigLoader instance (optional)
        """
        if config is None:
            from .config_loader import get_config
            config = get_config()
        self.config = config
        self.logger = logging.getLogger("DesignReview.AIInterface")
        self._prompt_export_dir: Optional[Path] = None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def set_prompt_export_dir(self, path: Path):
        """Set directory for exporting prompts when no API key is available."""
        self._prompt_export_dir = path

    def summarize_paper(
        self, paper_data: Dict[str, Any], backend: str = "local"
    ) -> str:
        """Summarize a paper's key contributions.

        Args:
            paper_data: Paper metadata dict
            backend: Which backend to use

        Returns:
            Summary text, or prompt file path if using local mode
        """
        prompt = f"""Summarize the following academic paper for a literature review.
Focus on: research aims, methodology, key findings, and relevance to design research.

Title: {paper_data.get('title', 'N/A')}
Authors: {paper_data.get('authors', 'N/A')}
Year: {paper_data.get('year', 'N/A')}
Journal: {paper_data.get('journal', 'N/A')}
Abstract: {paper_data.get('abstract', 'N/A')}

Provide a structured summary with:
1. Research aims (1 sentence)
2. Methodology (1-2 sentences)
3. Key findings (2-3 bullet points)
4. Relevance to design research (1 sentence)
"""
        return self._execute_or_export(prompt, backend, "summarize_paper")

    def classify_theme(
        self, paper_data: Dict[str, Any], theme_list: List[str], backend: str = "local"
    ) -> str:
        """Classify a paper into thematic categories.

        Args:
            paper_data: Paper metadata dict
            theme_list: List of possible themes
            backend: Which backend to use

        Returns:
            Theme classification result
        """
        themes_str = "\n".join(f"- {t}" for t in theme_list)
        prompt = f"""Classify the following paper into one or more of the themes below.

Title: {paper_data.get('title', 'N/A')}
Abstract: {paper_data.get('abstract', 'N/A')}
Keywords: {paper_data.get('keywords', 'N/A')}

Available Themes:
{themes_str}

Output format:
- Primary theme: [theme name]
- Secondary theme (if any): [theme name]
- Confidence: [high/medium/low]
- Rationale: [1 sentence]
"""
        return self._execute_or_export(prompt, backend, "classify_theme")

    def extract_method(
        self, paper_data: Dict[str, Any], backend: str = "local"
    ) -> str:
        """Extract methodological information from a paper.

        Args:
            paper_data: Paper metadata dict
            backend: Which backend to use

        Returns:
            Method extraction result
        """
        prompt = f"""Extract methodological information from this paper.

Title: {paper_data.get('title', 'N/A')}
Abstract: {paper_data.get('abstract', 'N/A')}

Output format:
- Research design: [e.g., experimental, case study, survey, mixed methods]
- Participants/sample: [description]
- Data collection: [methods]
- Data analysis: [approach]
- Methodological strength (1-5):
- Methodological limitation:
"""
        return self._execute_or_export(prompt, backend, "extract_method")

    def generate_review_outline(
        self,
        topic: str,
        review_type: str,
        key_themes: Optional[List[str]] = None,
        backend: str = "local",
    ) -> str:
        """Generate a detailed review paper outline.

        Args:
            topic: Research topic
            review_type: Type of review
            key_themes: Optional list of identified themes
            backend: Which backend to use

        Returns:
            Outline text
        """
        themes_section = ""
        if key_themes:
            themes_section = "Key Themes Identified:\n" + "\n".join(
                f"- {t}" for t in key_themes
            )

        prompt = f"""Generate a detailed outline for a {review_type.lower()} on the topic:
"{topic}"

{themes_section}

The outline should follow academic conventions for a {review_type.lower()}.
Include section headings, sub-headings, and brief descriptions of what each section should cover.
"""
        return self._execute_or_export(prompt, backend, "generate_outline")

    def draft_section(
        self,
        section_name: str,
        topic: str,
        key_papers: List[Dict[str, Any]],
        instructions: str = "",
        backend: str = "local",
    ) -> str:
        """Draft a section of the review paper.

        Args:
            section_name: Name of the section to draft
            topic: Research topic
            key_papers: List of relevant paper dicts for this section
            instructions: Optional writing instructions
            backend: Which backend to use

        Returns:
            Drafted section text
        """
        papers_summary = ""
        for i, paper in enumerate(key_papers[:10]):  # Limit to 10 papers
            papers_summary += (
                f"\n[{i+1}] {paper.get('authors', 'N/A')} ({paper.get('year', 'N/A')}). "
                f"{paper.get('title', 'N/A')}. "
                f"Key finding: {paper.get('Key_Findings', 'See abstract')}\n"
            )

        prompt = f"""Draft the "{section_name}" section for a literature review on "{topic}".

Key papers to cite:
{papers_summary}

Additional instructions: {instructions}

Write in academic style suitable for SSCI/AHCI journal submission.
Use proper citation format (Author, Year).
Focus on synthesis, not serial summary of papers.
"""
        return self._execute_or_export(prompt, backend, "draft_section")

    def polish_academic_language(
        self, text: str, backend: str = "local"
    ) -> str:
        """Polish academic writing style.

        Args:
            text: Raw draft text
            backend: Which backend to use

        Returns:
            Polished text
        """
        prompt = f"""Polish the following academic text for a SSCI/AHCI journal submission.
Improve clarity, conciseness, and academic tone. Do not change the meaning or add new content.

Text to polish:
---
{text}
---

Provide the polished version only.
"""
        return self._execute_or_export(prompt, backend, "polish_language")

    # ------------------------------------------------------------------
    # Internal execution logic
    # ------------------------------------------------------------------

    def _execute_or_export(self, prompt: str, backend: str, task_name: str) -> str:
        """Execute prompt via API or export to file.

        Args:
            prompt: The prompt to execute
            backend: 'claude', 'deepseek', 'openai', or 'local'
            task_name: Short name for export file naming

        Returns:
            API response text, or path to exported prompt file
        """
        if backend == "claude":
            return self._call_claude(prompt)
        elif backend == "deepseek":
            return self._call_deepseek(prompt)
        elif backend == "openai":
            return self._call_openai(prompt)
        else:
            # Default: export prompt to file
            return self._export_prompt(prompt, task_name)

    def _export_prompt(self, prompt: str, task_name: str) -> str:
        """Export a prompt as a markdown file for manual use.

        Args:
            prompt: The prompt text
            task_name: Task name for file naming

        Returns:
            Path to exported prompt file
        """
        if self._prompt_export_dir is None:
            self.logger.warning(
                "No prompt export directory set. Prompts will not be saved."
            )
            return f"[Prompt not saved - no export directory]\n\n{prompt}"

        self._prompt_export_dir.mkdir(parents=True, exist_ok=True)
        timestamp = __import__("datetime").datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{task_name}_prompt.md"
        filepath = self._prompt_export_dir / filename

        content = f"""# {task_name.replace('_', ' ').title()} Prompt

**Generated**: {timestamp}
**Backend**: local export (no API key configured)

## Instructions
Copy this prompt to Claude / DeepSeek / ChatGPT and paste the response back.

---

## Prompt

{prompt}

---

## Response
<!-- Paste AI response here -->
"""
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        self.logger.info(f"Prompt exported: {filepath}")
        return f"[Prompt exported to: {filepath}]"

    # ------------------------------------------------------------------
    # API-specific backends (stubs for v1)
    # ------------------------------------------------------------------

    def _call_claude(self, prompt: str) -> str:
        """Call Claude API (Anthropic).

        TODO: Implement when CLAUDE_API_KEY is configured.
        """
        api_key = self.config.claude_api_key
        if not api_key:
            self.logger.info("No Claude API key configured, exporting prompt instead")
            return self._export_prompt(prompt, "claude_call")

        # TODO: Implement actual Anthropic API call
        # import anthropic
        # client = anthropic.Anthropic(api_key=api_key)
        # message = client.messages.create(
        #     model="claude-sonnet-4-6",
        #     max_tokens=4000,
        #     messages=[{"role": "user", "content": prompt}]
        # )
        # return message.content[0].text
        return "[Claude API: Not yet implemented - use local export mode]"

    def _call_deepseek(self, prompt: str) -> str:
        """Call DeepSeek API.

        TODO: Implement when DEEPSEEK_API_KEY is configured.
        """
        api_key = self.config.deepseek_api_key
        if not api_key:
            self.logger.info("No DeepSeek API key configured, exporting prompt instead")
            return self._export_prompt(prompt, "deepseek_call")

        # TODO: Implement DeepSeek API call
        return "[DeepSeek API: Not yet implemented - use local export mode]"

    def _call_openai(self, prompt: str) -> str:
        """Call OpenAI-compatible API.

        TODO: Implement when OPENAI_API_KEY is configured.
        """
        api_key = self.config.openai_api_key
        if not api_key:
            self.logger.info("No OpenAI API key configured, exporting prompt instead")
            return self._export_prompt(prompt, "openai_call")

        # TODO: Implement OpenAI API call
        return "[OpenAI API: Not yet implemented - use local export mode]"

    # ------------------------------------------------------------------
    # Batch operations
    # ------------------------------------------------------------------

    def batch_summarize(
        self, records: List[Dict[str, Any]], project_dir: Path, backend: str = "local"
    ) -> List[str]:
        """Summarize multiple papers and save results.

        Args:
            records: List of paper metadata dicts
            project_dir: Project directory for saving prompts
            backend: Which backend to use

        Returns:
            List of summary texts or prompt paths
        """
        self.set_prompt_export_dir(project_dir / "07_writing" / "ai_prompts")
        results = []

        for i, record in enumerate(records):
            self.logger.info(f"Processing paper {i+1}/{len(records)}...")
            result = self.summarize_paper(record, backend=backend)
            results.append(result)

        return results

    def batch_classify_themes(
        self,
        records: List[Dict[str, Any]],
        theme_list: List[str],
        project_dir: Path,
        backend: str = "local",
    ) -> List[str]:
        """Classify multiple papers into themes.

        Args:
            records: List of paper metadata dicts
            theme_list: List of possible themes
            project_dir: Project directory
            backend: Which backend to use

        Returns:
            List of classification results
        """
        self.set_prompt_export_dir(project_dir / "07_writing" / "ai_prompts")
        results = []

        for i, record in enumerate(records):
            self.logger.info(f"Classifying paper {i+1}/{len(records)}...")
            result = self.classify_theme(record, theme_list, backend=backend)
            results.append(result)

        return results
