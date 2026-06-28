"""
Literature matrix builder for Design Review Workflow.
Generates structured Excel matrices for literature analysis.
"""

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import pandas as pd
except ImportError:
    pd = None

try:
    from openpyxl.utils import get_column_letter
except ImportError:
    get_column_letter = None


class MatrixBuilder:
    """Builds literature review matrices as Excel files.

    Generates three matrices:
    1. literature_matrix.xlsx - Complete literature catalog
    2. theme_clustering_template.xlsx - Theme clustering worksheet
    3. method_distribution_template.xlsx - Method distribution summary
    """

    # Full matrix columns
    MATRIX_COLUMNS = [
        "ID",
        "Title",
        "Authors",
        "Year",
        "Journal",
        "Database",
        "DOI",
        "Abstract",
        "Keywords",
        "Citation_Count",
        "Open_Access",
        "PDF_URL",
        "Document_Type",
        "Language",
        # Data provenance fields
        "Data_Mode",
        "Retrieval_Status",
        "Source_URL",
        "Verification_Status",
        # Analysis fields (to be filled by user or AI)
        "Relevance_Score",
        "Relevance_Level",
        "Inclusion_Decision",
        "Exclusion_Reason",
        "Review_Theme",
        "Research_Object",
        "Research_Method",
        "Theory_Framework",
        "Classification_Confidence",
        "Classification_Notes",
        "Sample_Data",
        "Key_Findings",
        "Limitations",
        "Design_Relevance",
        "Screening_Notes",
        "Notes",
    ]

    def __init__(self):
        self.logger = logging.getLogger("DesignReview.MatrixBuilder")

    def build_matrix(
        self,
        records: List[Dict[str, Any]],
        project_dir: Path,
        include_sample: bool = False,
        prefix: str = "",
    ) -> Path:
        """Build the main literature matrix Excel file.

        Args:
            records: List of standardized metadata dicts
            project_dir: Project root directory
            include_sample: Whether to include sample data marker
            prefix: Filename prefix (e.g., 'sample_' or 'real_')

        Returns:
            Path to generated matrix file
        """
        self.logger.info(f"Building literature matrix for {len(records)} records...")

        if pd is None:
            self.logger.error("pandas required for matrix building")
            return None

        # Build matrix rows
        rows = []
        for i, record in enumerate(records):
            row = {}

            # Standard fields
            row["ID"] = i + 1
            row["Title"] = record.get("title", "")
            row["Authors"] = record.get("authors", "")
            row["Year"] = record.get("year", "")
            row["Journal"] = record.get("journal", "")
            row["Database"] = record.get("source_database", "")
            row["DOI"] = record.get("doi", "")
            row["Abstract"] = record.get("abstract", "")[:500] if record.get("abstract") else ""
            row["Keywords"] = record.get("keywords", "")
            row["Citation_Count"] = record.get("citation_count", 0)
            row["Open_Access"] = record.get("open_access_status", "unknown")
            row["PDF_URL"] = record.get("pdf_url", "")
            row["Document_Type"] = record.get("document_type", "")
            row["Language"] = record.get("language", "en")

            # Data provenance fields
            row["Data_Mode"] = record.get("data_mode", "UNKNOWN")
            row["Retrieval_Status"] = record.get("retrieval_status", "UNKNOWN")
            row["Source_URL"] = record.get("source_url", "")
            row["Verification_Status"] = record.get("verification_status", "unverified")

            # Analysis fields - populated by quality modules
            row["Relevance_Score"] = record.get("Relevance_Score", "")
            row["Relevance_Level"] = record.get("Relevance_Level", "")
            row["Inclusion_Decision"] = record.get("Initial_Screening_Decision", "")
            row["Exclusion_Reason"] = ""
            row["Review_Theme"] = record.get("Review_Theme", "")
            row["Research_Object"] = ""
            row["Research_Method"] = record.get("Research_Method", "")
            row["Theory_Framework"] = record.get("Theory_Framework", "")
            row["Classification_Confidence"] = record.get("Classification_Confidence", "")
            row["Classification_Notes"] = record.get("Classification_Notes", "")
            row["Sample_Data"] = ""
            row["Key_Findings"] = ""
            row["Limitations"] = ""
            row["Design_Relevance"] = ""
            row["Screening_Notes"] = record.get("Screening_Notes", "")
            row["Notes"] = ""

            # Mark sample data
            if record.get("data_mode") == "SAMPLE":
                row["Notes"] = "*** SAMPLE DATA - NOT REAL LITERATURE - FOR DEMO ONLY ***"

            rows.append(row)

        df = pd.DataFrame(rows, columns=self.MATRIX_COLUMNS)

        # Save with prefix
        filename = f"{prefix}literature_matrix.xlsx"
        filepath = project_dir / "06_analysis" / filename
        filepath.parent.mkdir(parents=True, exist_ok=True)
        self._save_formatted_excel(df, filepath)
        self.logger.info(f"Literature matrix saved: {filepath} ({len(rows)} records)")

        return filepath

    def build_theme_template(self, project_dir: Path) -> Path:
        """Build an empty theme clustering template.

        Args:
            project_dir: Project root directory

        Returns:
            Path to template file
        """
        if pd is None:
            self.logger.error("pandas required")
            return None

        df = pd.DataFrame(
            columns=[
                "Theme_ID",
                "Theme_Name",
                "Description",
                "Paper_IDs",
                "Paper_Count",
                "Key_Insight",
            ]
        )

        # Pre-populate with common design themes as example
        sample_themes = [
            ["T1", "Theme Name 1", "Description...", "", "", ""],
            ["T2", "Theme Name 2", "Description...", "", "", ""],
            ["T3", "Theme Name 3", "Description...", "", "", ""],
            ["T4", "Theme Name 4", "Description...", "", "", ""],
        ]
        for t in sample_themes:
            df.loc[len(df)] = t

        filepath = project_dir / "06_analysis" / "theme_clustering_template.xlsx"
        self._save_formatted_excel(df, filepath)
        self.logger.info(f"Theme template saved: {filepath}")
        return filepath

    def build_method_template(self, project_dir: Path) -> Path:
        """Build method distribution summary template.

        Args:
            project_dir: Project root directory

        Returns:
            Path to template file
        """
        if pd is None:
            self.logger.error("pandas required")
            return None

        df = pd.DataFrame(
            columns=[
                "Method_Category",
                "Count",
                "Paper_IDs",
                "Percentage",
                "Notes",
            ]
        )

        # Pre-populate with common methods
        common_methods = [
            ["Experimental / Quasi-experimental", "", "", "", ""],
            ["Survey / Questionnaire", "", "", "", ""],
            ["Qualitative (Interview/Focus Group)", "", "", "", ""],
            ["Case Study", "", "", "", ""],
            ["Mixed Methods", "", "", "", ""],
            ["Design-Based Research", "", "", "", ""],
            ["Action Research", "", "", "", ""],
            ["Content Analysis", "", "", "", ""],
            ["Systematic / Scoping Review", "", "", "", ""],
            ["Computational / AI-based", "", "", "", ""],
            ["Theoretical / Conceptual", "", "", "", ""],
            ["Other", "", "", "", ""],
        ]
        for m in common_methods:
            df.loc[len(df)] = m

        filepath = project_dir / "06_analysis" / "method_distribution_template.xlsx"
        self._save_formatted_excel(df, filepath)
        self.logger.info(f"Method template saved: {filepath}")
        return filepath

    def build_search_log(
        self,
        project_dir: Path,
        query_log: Optional[Dict[str, Any]] = None,
    ) -> Path:
        """Build a search log Excel file.

        Args:
            project_dir: Project root directory
            query_log: Dict with search execution data

        Returns:
            Path to search log file
        """
        if pd is None:
            self.logger.error("pandas required")
            return None

        df = pd.DataFrame(
            columns=[
                "Date",
                "Database",
                "Query",
                "Results_Count",
                "Notes",
                "Screenshot_File",
            ]
        )

        if query_log:
            for entry in query_log:
                df.loc[len(df)] = entry

        filepath = project_dir / "01_search_logs" / "search_log.xlsx"
        self._save_formatted_excel(df, filepath)
        self.logger.info(f"Search log saved: {filepath}")
        return filepath

    def _save_formatted_excel(self, df, filepath: Path):
        """Save DataFrame as formatted Excel with frozen header and autofit."""
        if pd is None:
            df.to_excel(filepath, index=False)
            return

        if get_column_letter is not None:
            try:
                with pd.ExcelWriter(filepath, engine="openpyxl") as writer:
                    df.to_excel(writer, index=False, sheet_name="Sheet1")
                    ws = writer.sheets["Sheet1"]
                    ws.freeze_panes = "A2"
                    for col_idx, col_name in enumerate(df.columns, 1):
                        max_len = max(
                            len(str(col_name)),
                            df[col_name].astype(str).str.len().max() if len(df) > 0 else 0,
                        )
                        adjusted_width = min(max_len + 2, 60)
                        ws.column_dimensions[get_column_letter(col_idx)].width = adjusted_width
                return
            except Exception:
                pass

        # Fallback: save without formatting
        df.to_excel(filepath, index=False)
