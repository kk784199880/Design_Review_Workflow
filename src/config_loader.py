"""
Configuration loader for Design Review Workflow.
Loads YAML configs and .env variables.
"""

import os
from pathlib import Path
from typing import Any, Dict, Optional

import yaml

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


class ConfigLoader:
    """Handles loading and merging of configuration files."""

    def __init__(self, config_dir: Optional[Path] = None):
        """Initialize with path to config directory.

        Args:
            config_dir: Path to config/ directory. Auto-detected if None.
        """
        if config_dir is None:
            config_dir = Path(__file__).resolve().parent.parent / "config"
        self.config_dir = Path(config_dir)
        self._cache: Dict[str, Any] = {}

    def load_yaml(self, filename: str) -> Dict[str, Any]:
        """Load a YAML config file with caching.

        Args:
            filename: YAML filename (e.g. 'search_sources.yaml')

        Returns:
            Parsed YAML as dict
        """
        if filename in self._cache:
            return self._cache[filename]

        filepath = self.config_dir / filename
        if not filepath.exists():
            raise FileNotFoundError(f"Config file not found: {filepath}")

        with open(filepath, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}

        self._cache[filename] = data
        return data

    def get_project_template(self) -> Dict[str, Any]:
        """Get project template configuration."""
        return self.load_yaml("project_template.yaml")

    def get_search_sources(self) -> Dict[str, Any]:
        """Get search source configuration."""
        return self.load_yaml("search_sources.yaml")

    def get_review_types(self) -> Dict[str, Any]:
        """Get review type definitions."""
        return self.load_yaml("review_types.yaml")

    def get_journal_filters(self) -> Dict[str, Any]:
        """Get journal filter configuration."""
        return self.load_yaml("journal_filters.yaml")

    def get_env(self, key: str, default: Any = None) -> Any:
        """Get an environment variable with optional default.

        Args:
            key: Environment variable name
            default: Fallback value

        Returns:
            Value from environment or default
        """
        return os.getenv(key, default)

    @property
    def log_level(self) -> str:
        return self.get_env("LOG_LEVEL", "INFO")

    @property
    def use_sample_data(self) -> bool:
        val = self.get_env("USE_SAMPLE_DATA", "false")
        return val.lower() in ("true", "1", "yes")

    @property
    def unpaywall_email(self) -> Optional[str]:
        return self.get_env("UNPAYWALL_EMAIL")

    @property
    def semantic_scholar_api_key(self) -> Optional[str]:
        return self.get_env("SEMANTIC_SCHOLAR_API_KEY")

    @property
    def claude_api_key(self) -> Optional[str]:
        return self.get_env("CLAUDE_API_KEY")

    @property
    def deepseek_api_key(self) -> Optional[str]:
        return self.get_env("DEEPSEEK_API_KEY")

    @property
    def openai_api_key(self) -> Optional[str]:
        return self.get_env("OPENAI_API_KEY")

    @property
    def request_timeout(self) -> int:
        return int(self.get_env("REQUEST_TIMEOUT", "30"))

    @property
    def max_results_per_source(self) -> int:
        return int(self.get_env("MAX_RESULTS_PER_SOURCE", "200"))


# Global singleton
_config_instance: Optional[ConfigLoader] = None


def get_config() -> ConfigLoader:
    """Get the global ConfigLoader singleton."""
    global _config_instance
    if _config_instance is None:
        _config_instance = ConfigLoader()
    return _config_instance
