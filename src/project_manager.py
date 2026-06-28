"""
Project manager for Design Review Workflow.
Creates and manages review project directories.
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

from .utils import ensure_dir, get_project_root, make_project_name


class ProjectManager:
    """Manages creation and lifecycle of review projects."""

    def __init__(self, projects_root: Optional[Path] = None):
        """Initialize with projects directory.

        Args:
            projects_root: Root directory for projects. Auto-detected if None.
        """
        if projects_root is None:
            projects_root = get_project_root() / "projects"
        self.projects_root = Path(projects_root)
        ensure_dir(self.projects_root)
        self.logger = logging.getLogger("DesignReview.ProjectManager")

    def create_project(self, config: Dict[str, Any]) -> Path:
        """Create a new review project with full folder structure.

        Args:
            config: Project configuration dict with keys:
                - topic: Research topic string
                - language: 'English' | 'Chinese' | 'Bilingual'
                - review_type: Review type name
                - time_range: Dict with 'start' and 'end' years
                - databases: List of database names
                - generate_cn_template: bool
                - generate_en_template: bool
                - inclusion_criteria: Optional list
                - exclusion_criteria: Optional list

        Returns:
            Path to created project directory
        """
        topic = config.get("topic", "Untitled_Review")
        project_name = make_project_name(topic)
        project_dir = self.projects_root / project_name
        ensure_dir(project_dir)

        self.logger.info(f"Creating project: {project_name}")
        self.logger.info(f"Project directory: {project_dir}")

        # Create folder structure
        folders = [
            "00_project_config",
            "01_search_logs",
            "02_metadata_raw",
            "03_metadata_cleaned",
            "04_pdfs/open_access",
            "04_pdfs/manual_upload",
            "04_pdfs/unavailable",
            "05_reading_cards",
            "06_analysis",
            "07_writing",
            "08_exports",
        ]
        for folder in folders:
            ensure_dir(project_dir / folder)

        # Save project config
        self._save_topic_config(project_dir, config)
        self._save_search_strategy_stub(project_dir, config)
        self._save_inclusion_exclusion(project_dir, config)

        self.logger.info(f"Project created successfully: {project_dir}")
        return project_dir

    def _save_topic_config(self, project_dir: Path, config: Dict[str, Any]):
        """Save topic configuration as YAML."""
        topic_config = {
            "topic": config.get("topic", "Untitled"),
            "project_name": config.get("topic", "Untitled"),
            "created_at": datetime.now().isoformat(),
            "language": config.get("language", "English"),
            "review_type": config.get("review_type", "Scoping Review"),
            "time_range": config.get("time_range", {"start": 2015, "end": 2026}),
            "databases": config.get("databases", ["OpenAlex", "Crossref"]),
            "generate_cn_template": config.get("generate_cn_template", False),
            "generate_en_template": config.get("generate_en_template", True),
            "ai_model": config.get("ai_model", "claude"),
            "inclusion_criteria": config.get("inclusion_criteria", []),
            "exclusion_criteria": config.get("exclusion_criteria", []),
            # v0.4.7: Full-text acquisition strategy
            "full_text_strategy": {
                "mode": config.get("full_text_strategy", "auto_downgrade"),
                "download_oa": config.get("download_oa", True),
                "allow_paywall_bypass": False,
                "auto_downgrade_non_oa": config.get("full_text_strategy", "auto_downgrade") == "auto_downgrade",
            },
            "enable_full_text_acquisition": config.get("enable_full_text_acquisition", True),
        }
        # Save topic preset if used
        if config.get("topic_preset"):
            topic_config["topic_preset"] = config["topic_preset"]
        if config.get("preset_keywords"):
            topic_config["preset_keywords"] = config["preset_keywords"]
        if config.get("preset_exclude_keywords"):
            topic_config["preset_exclude_keywords"] = config["preset_exclude_keywords"]

        filepath = project_dir / "00_project_config" / "topic.yaml"
        with open(filepath, "w", encoding="utf-8") as f:
            yaml.dump(topic_config, f, allow_unicode=True, default_flow_style=False)
        self.logger.info(f"Saved topic config: {filepath}")

    def _save_search_strategy_stub(self, project_dir: Path, config: Dict[str, Any]):
        """Save a placeholder search strategy file.

        This will be populated by query_builder.py later.
        """
        content = f"""# Search Strategy

## Project
- **Topic**: {config.get('topic', 'TBD')}
- **Review Type**: {config.get('review_type', 'TBD')}
- **Generated**: {datetime.now().isoformat()}

## Search Terms
<!-- Will be populated by query_builder.py -->

## Database Queries
<!-- Will be populated by query_builder.py -->

## Notes
<!-- Manual modifications go here -->
"""
        filepath = project_dir / "00_project_config" / "search_strategy.md"
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        self.logger.info(f"Saved search strategy stub: {filepath}")

    def _save_inclusion_exclusion(
        self, project_dir: Path, config: Dict[str, Any]
    ):
        """Save inclusion/exclusion criteria template."""
        content = f"""# Inclusion and Exclusion Criteria

## Project: {config.get('topic', 'TBD')}

## Inclusion Criteria
{self._format_criteria_list(config.get('inclusion_criteria', []))}

## Exclusion Criteria
{self._format_criteria_list(config.get('exclusion_criteria', []))}

## Default Inclusion Criteria (Design Research)
- Published in peer-reviewed journals (SSCI/AHCI/Scopus indexed)
- English language (or Chinese if applicable)
- Empirical or theoretical contributions related to design
- Published between {config.get('time_range', {}).get('start', 2015)} and {config.get('time_range', {}).get('end', 2026)}

## Default Exclusion Criteria
- Conference abstracts or posters without full text
- Editorials, book reviews, or opinion pieces without research data
- Duplicate publications of the same study
- Non-English publications (for English-language reviews)

## Screening Notes
<!-- Add manual screening notes here -->
"""
        filepath = (
            project_dir / "00_project_config" / "inclusion_exclusion_criteria.md"
        )
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        self.logger.info(f"Saved inclusion/exclusion criteria: {filepath}")

    @staticmethod
    def _format_criteria_list(criteria: List[str]) -> str:
        if not criteria:
            return "<!-- Define criteria -->\n"
        return "\n".join(f"- {c}" for c in criteria)

    def list_projects(self) -> List[Path]:
        """List all existing review projects."""
        projects = sorted(
            [p for p in self.projects_root.iterdir() if p.is_dir()],
            reverse=True,
        )
        return projects

    def get_project_config(self, project_dir: Path) -> Dict[str, Any]:
        """Load the topic.yaml config from an existing project."""
        config_path = project_dir / "00_project_config" / "topic.yaml"
        if not config_path.exists():
            raise FileNotFoundError(f"Project config not found: {config_path}")
        with open(config_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
