"""
Shared helpers for the Streamlit workbench.
File discovery, safe loading, pipeline running, config checks.
"""

import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
import yaml

from src.utils import get_project_root


# ---------------------------------------------------------------------------
# Project Discovery
# ---------------------------------------------------------------------------

def discover_projects() -> List[Dict[str, Any]]:
    """Scan projects/ folder and return project metadata for the dashboard."""
    projects_root = get_project_root() / "projects"
    if not projects_root.exists():
        return []

    results = []
    # Sort by modification time, newest first
    sorted_entries = sorted(
        projects_root.iterdir(),
        key=lambda p: p.stat().st_mtime if p.is_dir() else 0,
        reverse=True,
    )
    for entry in sorted_entries:
        if not entry.is_dir():
            continue
        topic = _load_topic_config(entry)
        status = load_project_status_simple(entry)
        mtime = _format_mtime(entry)
        results.append({
            "name": entry.name,
            "path": entry,
            "topic": topic.get("topic", entry.name),
            "review_type": topic.get("review_type", "Unknown"),
            "created_at": topic.get("created_at", ""),
            "year_range": f"{topic.get('time_range', {}).get('start', '?')}-{topic.get('time_range', {}).get('end', '?')}",
            "current_stage": status.get("current_stage", "unknown"),
            "total_records": status.get("total_records", 0),
            "last_modified": mtime,
            "mtime_ts": entry.stat().st_mtime,
        })
    return results


def _load_topic_config(project_dir: Path) -> Dict[str, Any]:
    """Load topic.yaml from a project directory."""
    topic_file = project_dir / "00_project_config" / "topic.yaml"
    return safe_load_yaml(topic_file)


def _format_mtime(path: Path) -> str:
    """Format directory modification time for display."""
    try:
        mtime = path.stat().st_mtime
        return datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M")
    except OSError:
        return ""


# ---------------------------------------------------------------------------
# Stage Detection (filesystem-based, used when project_status.json missing)
# ---------------------------------------------------------------------------

STAGE_DETECTION_RULES: List[tuple] = [
    ("01_project_created",       lambda d: (d / "00_project_config" / "topic.yaml").exists()),
    ("02_search_queries",        lambda d: list((d / "01_search_logs").glob("*.xlsx"))),
    ("03_metadata_fetch",        lambda d: list((d / "02_metadata_raw").glob("*.json"))),
    ("04_deduplication",         lambda d: (d / "03_metadata_cleaned" / "real_duplicate_report.md").exists()
                                         or (d / "03_metadata_cleaned" / "sample_duplicate_report.md").exists()),
    ("05_oa_check",              lambda d: (d / "04_pdfs" / "oa_status_report.md").exists()),
    ("06_verification",          lambda d: (d / "03_metadata_cleaned" / "verification_report.md").exists()),
    ("07_relevance_scoring",     lambda d: (d / "03_metadata_cleaned" / "relevance_report.md").exists()),
    ("08_classification",        lambda d: (d / "06_analysis" / "real_classification_matrix.xlsx").exists()
                                         or (d / "06_analysis" / "classification_matrix.xlsx").exists()),
    ("09_prisma",                lambda d: (d / "06_analysis" / "real_prisma_flow.svg").exists()
                                         or (d / "06_analysis" / "prisma_flow.svg").exists()),
    ("10_visualization",         lambda d: list((d / "06_analysis" / "figures").glob("*.png"))),
    ("11_outputs",               lambda d: (d / "06_analysis" / "real_literature_matrix.xlsx").exists()
                                         or (d / "06_analysis" / "literature_matrix.xlsx").exists()),
    ("12_quality_audit",         lambda d: (d / "06_analysis" / "data_quality_audit_report.md").exists()),
    ("13_candidate_pools",       lambda d: (d / "07_candidate_pools" / "final_candidate_pool.xlsx").exists()),
    ("14_ai_reading_prompts",    lambda d: list((d / "10_ai_reading" / "prompt_batches").glob("batch_*_prompt.md"))),
    ("15_ai_outputs_imported",   lambda d: list((d / "10_ai_reading" / "ai_outputs").glob("batch_*_output.json"))),
]


def detect_project_stage(project_dir: Path) -> Dict[str, Any]:
    """Auto-detect pipeline stage from filesystem when project_status.json is missing."""
    stages = {}
    for stage_key, check_fn in STAGE_DETECTION_RULES:
        try:
            result = check_fn(project_dir)
            status = "complete" if result else "pending"
        except Exception:
            status = "pending"
        stages[stage_key] = {"status": status, "timestamp": None}

    current = "01_project_created"
    for stage_key, _ in STAGE_DETECTION_RULES:
        if stages.get(stage_key, {}).get("status") == "complete":
            current = stage_key

    return {"current_stage": current, "stages": stages, "total_records": 0}


def load_project_status_simple(project_dir: Path) -> Dict[str, Any]:
    """Load project_status.json, or auto-detect if missing."""
    status_file = project_dir / "project_status.json"
    if status_file.exists():
        status = safe_load_json(status_file)
        if status and "stages" in status:
            return status
    return detect_project_stage(project_dir)


# ---------------------------------------------------------------------------
# File Discovery
# ---------------------------------------------------------------------------

def find_file(project_dir: Path, *rel_paths: str) -> Optional[Path]:
    """Try multiple relative paths, return first that exists."""
    for rel in rel_paths:
        candidate = project_dir / rel
        if candidate.exists():
            return candidate
    return None


def find_all_files(project_dir: Path, glob_pattern: str) -> List[Path]:
    """Find files matching glob pattern within a project directory."""
    try:
        return sorted(project_dir.glob(glob_pattern))
    except Exception:
        return []


# ---------------------------------------------------------------------------
# Safe Loaders (never crash on missing/corrupt files)
# ---------------------------------------------------------------------------

def safe_load_excel(filepath: Optional[Path], **kwargs) -> Optional[pd.DataFrame]:
    """Load Excel file safely. Returns None if file missing or corrupt."""
    if filepath is None or not filepath.exists():
        return None
    try:
        return pd.read_excel(filepath, **kwargs)
    except Exception:
        return None


def safe_load_yaml(filepath: Path) -> Dict[str, Any]:
    """Load YAML file safely. Returns {} if missing or corrupt."""
    if not filepath.exists():
        return {}
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except Exception:
        return {}


def safe_load_md(filepath: Optional[Path]) -> str:
    """Load markdown/text file safely. Returns '' if missing."""
    if filepath is None or not filepath.exists():
        return ""
    try:
        return filepath.read_text(encoding="utf-8")
    except Exception:
        return ""


def safe_load_json(filepath: Path) -> Dict[str, Any]:
    """Load JSON file safely. Returns {} if missing or corrupt."""
    if not filepath.exists():
        return {}
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


# ---------------------------------------------------------------------------
# Pipeline Runner
# ---------------------------------------------------------------------------

def run_pipeline_subprocess(
    args: List[str],
    status_container,
    timeout: int = 600,
) -> tuple:
    """Run a script via subprocess, streaming output to a Streamlit container.

    Returns (success: bool, full_output: str).
    """
    cmd = [sys.executable] + args
    all_output: List[str] = []

    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        cwd=str(get_project_root()),
    )

    try:
        for line in iter(process.stdout.readline, ""):
            if line:
                all_output.append(line)
                status_container.write(line.strip())

        process.wait(timeout=timeout)

        if process.returncode == 0:
            return True, "".join(all_output)
        return False, "".join(all_output)

    except subprocess.TimeoutExpired:
        process.kill()
        all_output.append("\n[TIMEOUT] Pipeline exceeded time limit and was terminated.")
        return False, "".join(all_output)


# ---------------------------------------------------------------------------
# Config / API Key Helpers
# ---------------------------------------------------------------------------

def check_api_keys() -> Dict[str, bool]:
    """Check which API keys are configured in environment."""
    keys = [
        "CLAUDE_API_KEY",
        "DEEPSEEK_API_KEY",
        "OPENAI_API_KEY",
        "SEMANTIC_SCHOLAR_API_KEY",
        "UNPAYWALL_EMAIL",
    ]
    result = {}
    for key in keys:
        val = None
        try:
            from src.config_loader import ConfigLoader
            val = ConfigLoader().get_env(key)
        except Exception:
            pass
        result[key] = bool(val)
    return result


def get_env_value(key: str, default: str = "") -> str:
    """Get a single environment variable value."""
    try:
        from src.config_loader import ConfigLoader
        return ConfigLoader().get_env(key, default) or default
    except Exception:
        return default


# ---------------------------------------------------------------------------
# Display Helpers
# ---------------------------------------------------------------------------

def format_record_count(n) -> str:
    """Format numbers: 1234 -> '1,234'."""
    if n is None:
        return "0"
    return f"{int(n):,}"
