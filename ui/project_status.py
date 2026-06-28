"""
Read and write project_status.json for pipeline stage tracking.

Each project gets a project_status.json in its root directory.
The Streamlit UI reads this to display stage progress.
Pipeline scripts update this on completion.
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

STAGE_KEYS = [
    "01_project_created",
    "02_search_queries",
    "03_metadata_fetch",
    "04_deduplication",
    "05_oa_check",
    "06_verification",
    "07_relevance_scoring",
    "08_classification",
    "09_prisma",
    "10_visualization",
    "11_outputs",
    "12_quality_audit",
    "13_candidate_pools",
    "14_ai_reading_prompts",
    "15_ai_outputs_imported",
]


class ProjectStatus:
    """Manage project_status.json for a single project."""

    def __init__(self, project_dir: Path):
        self.project_dir = Path(project_dir)
        self.filepath = self.project_dir / "project_status.json"

    def load(self) -> Dict[str, Any]:
        """Load status from file. If missing, auto-detect from filesystem."""
        if self.filepath.exists():
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if data and "stages" in data:
                    return data
            except (json.JSONDecodeError, OSError):
                pass
        return self._auto_detect()

    def save(self, data: Dict[str, Any]) -> None:
        """Write status to file."""
        data["updated_at"] = datetime.now(timezone.utc).isoformat()
        data.setdefault("version", "0.4.2")
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def update_stage(self, stage_key: str, status: str, **extra) -> None:
        """Update a single stage's status and optional metadata."""
        data = self.load()
        data.setdefault("stages", {})
        entry = {"status": status, "timestamp": datetime.now(timezone.utc).isoformat()}
        entry.update(extra)
        data["stages"][stage_key] = entry

        # Advance current_stage
        if status == "complete":
            completed = [k for k in STAGE_KEYS if data["stages"].get(k, {}).get("status") == "complete"]
            if completed:
                data["current_stage"] = completed[-1]

        self.save(data)

    def get_current_stage(self) -> str:
        """Return the current pipeline stage key."""
        return self.load().get("current_stage", "01_project_created")

    def is_ready(self, stage_key: str) -> bool:
        """Check if a specific stage is complete."""
        data = self.load()
        return data.get("stages", {}).get(stage_key, {}).get("status") == "complete"

    # ------------------------------------------------------------------
    # Auto-detection (when project_status.json doesn't exist yet)
    # ------------------------------------------------------------------

    def _auto_detect(self) -> Dict[str, Any]:
        """Scan the filesystem to infer pipeline progress."""
        from .ui_utils import detect_project_stage

        result = detect_project_stage(self.project_dir)
        result["project_name"] = self.project_dir.name
        result["version"] = "0.4.2"
        result["_auto_detected"] = True
        return result

    def initialize_from_scratch(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Create a fresh project_status.json for a new project."""
        stages = {}
        for key in STAGE_KEYS:
            stages[key] = {"status": "pending", "timestamp": None}
        stages["01_project_created"] = {
            "status": "complete",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

        data = {
            "version": "0.4.2",
            "project_name": self.project_dir.name,
            "created_at": config.get("created_at", datetime.now(timezone.utc).isoformat()),
            "current_stage": "01_project_created",
            "stages": stages,
            "total_records": 0,
        }
        self.save(data)
        return data
