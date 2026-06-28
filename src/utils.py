"""
Utility functions for Design Review Workflow.
"""

import os
import re
import json
import logging
from datetime import datetime
from pathlib import Path


def setup_logging(log_level: str = "INFO", log_file: str = None) -> logging.Logger:
    """Configure logging for the workflow system.

    Args:
        log_level: One of DEBUG, INFO, WARNING, ERROR
        log_file: Optional path to log file

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger("DesignReview")
    logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))

    if not logger.handlers:
        formatter = logging.Formatter(
            "[%(asctime)s] [%(levelname)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)

        if log_file:
            file_handler = logging.FileHandler(log_file, encoding="utf-8")
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)

    return logger


def get_project_root() -> Path:
    """Get the absolute path to the Design_Review_Workflow directory."""
    return Path(__file__).resolve().parent.parent


def slugify(text: str) -> str:
    """Convert text to a filesystem-safe slug.

    Args:
        text: Input string

    Returns:
        Slugified string
    """
    text = text.strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[-\s]+", "_", text)
    return text[:120]


def make_project_name(topic: str) -> str:
    """Generate a unique project folder name from topic, date, and time.

    Args:
        topic: Research topic string

    Returns:
        Project folder name like '20260627_235930_Generative_AI_in_Design_Education'
    """
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    slug = slugify(topic)
    return f"{ts}_{slug}"


def ensure_dir(path: Path) -> Path:
    """Create directory if it doesn't exist."""
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_json(data, filepath: Path, logger=None):
    """Save data as JSON with consistent formatting."""
    filepath = Path(filepath)
    ensure_dir(filepath.parent)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)
    if logger:
        logger.info(f"Saved JSON: {filepath}")


def load_json(filepath: Path):
    """Load JSON file."""
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def normalize_title(title: str) -> str:
    """Normalize a paper title for comparison.

    Args:
        title: Raw title string

    Returns:
        Normalized title (lowercase, stripped punctuation, collapsed whitespace)
    """
    if not title:
        return ""
    title = title.lower().strip()
    title = re.sub(r"[^a-z0-9\s]", "", title)
    title = re.sub(r"\s+", " ", title)
    return title.strip()


def normalize_doi(doi: str) -> str:
    """Normalize a DOI string.

    Handles: URL prefixes, 'DOI:' prefix, trailing punctuation,
    spaces, and other common formatting issues.

    Args:
        doi: Raw DOI string

    Returns:
        Lowercase, trimmed DOI like '10.1234/test.1'
    """
    if not doi:
        return ""
    doi = doi.strip().lower()
    # Remove URL prefixes
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi)
    doi = re.sub(r"^http://dx\.doi\.org/", "", doi)
    # Remove 'doi:' or 'DOI:' prefix (case-insensitive after lower)
    doi = re.sub(r"^doi:\s*", "", doi)
    # Remove trailing punctuation: . , ; : /
    doi = re.sub(r"[.,;:/]+$", "", doi)
    # Collapse internal spaces
    doi = re.sub(r"\s+", "", doi)
    return doi.strip()


def normalize_title_for_matching(title: str) -> str:
    """Normalize a title for fuzzy/similarity matching.

    More aggressive than normalize_title — removes all punctuation,
    collapses whitespace, and sorts words for better difflib comparison.

    Args:
        title: Raw title string

    Returns:
        Normalized title optimized for similarity comparison
    """
    if not title:
        return ""
    title = title.lower().strip()
    # Remove all punctuation and special characters
    title = re.sub(r"[^a-z0-9\s]", " ", title)
    # Collapse whitespace
    title = re.sub(r"\s+", " ", title)
    return title.strip()


def normalize_author_name(author: str) -> str:
    """Normalize an author name for comparison.

    Handles: 'Last, First' → 'first last', removes periods,
    collapses whitespace, lowercases.

    Args:
        author: Raw author name string

    Returns:
        Normalized author name like 'first last'
    """
    if not author:
        return ""
    author = author.strip().lower()
    # Remove periods from initials
    author = re.sub(r"\.", "", author)
    # If 'Last, First' format, convert to 'First Last'
    if "," in author:
        parts = author.split(",", 1)
        last = parts[0].strip()
        first = parts[1].strip() if len(parts) > 1 else ""
        author = f"{first} {last}"
    # Collapse whitespace
    author = re.sub(r"\s+", " ", author)
    return author.strip()


def timestamp() -> str:
    """Get current ISO-format timestamp."""
    return datetime.now().isoformat()


def mark_sample(func):
    """Decorator to mark a function as returning sample/demo data."""
    func._is_sample = True
    return func


# Standard metadata fields for all imported literature
STANDARD_FIELDS = [
    "title",
    "authors",
    "year",
    "journal",
    "abstract",
    "keywords",
    "doi",
    "url",
    "source_database",
    "citation_count",
    "open_access_status",
    "pdf_url",
    "document_type",
    "language",
    "retrieved_at",
]
