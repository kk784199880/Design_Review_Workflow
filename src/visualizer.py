"""Basic bibliometric visualizations for Design Review Workflow."""

import logging
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
except ImportError:
    plt = None

try:
    import pandas as pd
except ImportError:
    pd = None


class Visualizer:
    """Generates publication charts and descriptive statistics."""

    def __init__(self):
        self.logger = logging.getLogger("DesignReview.Visualizer")
        if plt is not None:
            self._setup_style()

    def _setup_style(self):
        """Set academic matplotlib style."""
        plt.rcParams.update({
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.titlesize": 12,
            "axes.labelsize": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "figure.dpi": 150,
            "savefig.dpi": 300,
            "savefig.format": "png",
            "savefig.bbox": "tight",
            "figure.facecolor": "white",
        })

    def generate_all(
        self, records: List[Dict[str, Any]], project_dir: Path
    ) -> List[Path]:
        """Generate all charts and descriptive stats. Returns paths."""
        if plt is None:
            self.logger.warning("matplotlib not available, skipping charts")
            return []

        out_dir = project_dir / "06_analysis" / "figures"
        out_dir.mkdir(parents=True, exist_ok=True)

        paths = []
        for method_name in [
            "plot_year_distribution",
            "plot_source_distribution",
            "plot_relevance_levels",
            "plot_document_types",
            "plot_oa_status",
        ]:
            try:
                method = getattr(self, method_name)
                path = method(records, out_dir)
                if path:
                    paths.append(path)
            except Exception as e:
                self.logger.warning(f"{method_name} failed: {e}")

        # Descriptive statistics
        try:
            stats_path = self.build_descriptive_stats(records, project_dir)
            if stats_path:
                paths.append(stats_path)
        except Exception as e:
            self.logger.warning(f"Descriptive stats failed: {e}")

        self.logger.info(f"Generated {len(paths)} visualization outputs")
        return paths

    def plot_year_distribution(
        self, records: List[Dict[str, Any]], out_dir: Path
    ) -> Path:
        """Bar chart: publications per year."""
        years = [
            r.get("year") for r in records
            if r.get("year") and isinstance(r.get("year"), (int, float))
        ]
        if not years:
            self.logger.warning("No valid years for year distribution chart")
            return Path(".")

        year_counts = Counter(int(y) for y in years)
        sorted_years = sorted(year_counts.keys())
        counts = [year_counts[y] for y in sorted_years]

        fig, ax = plt.subplots(figsize=(10, 5))
        ax.bar(sorted_years, counts, color="#4472C4", width=0.7)
        ax.set_xlabel("Publication Year")
        ax.set_ylabel("Number of Records")
        ax.set_title("Publication Trend by Year")
        ax.set_xticks(sorted_years)
        ax.set_xticklabels(sorted_years, rotation=45, ha="right")
        ax.yaxis.set_major_locator(plt.MaxNLocator(integer=True))

        filepath = out_dir / "publication_trend_by_year.png"
        fig.savefig(filepath)
        plt.close(fig)
        self.logger.info(f"Saved: {filepath}")
        return filepath

    def plot_source_distribution(
        self, records: List[Dict[str, Any]], out_dir: Path
    ) -> Path:
        """Horizontal bar chart: records per source database."""
        sources = Counter(
            r.get("source_database", "unknown") for r in records
        )
        sorted_sources = sources.most_common()

        fig, ax = plt.subplots(figsize=(8, 4))
        labels = [s[0] for s in sorted_sources]
        values = [s[1] for s in sorted_sources]
        ax.barh(labels, values, color="#5B9BD5")
        ax.set_xlabel("Number of Records")
        ax.set_title("Source Database Distribution")
        ax.xaxis.set_major_locator(plt.MaxNLocator(integer=True))

        filepath = out_dir / "source_database_distribution.png"
        fig.savefig(filepath)
        plt.close(fig)
        self.logger.info(f"Saved: {filepath}")
        return filepath

    def plot_relevance_levels(
        self, records: List[Dict[str, Any]], out_dir: Path
    ) -> Path:
        """Bar chart: records by relevance level."""
        levels = Counter(
            r.get("Relevance_Level", "unscored") for r in records
        )
        order = ["high", "medium", "low", "exclude_candidate", "unscored"]
        colors = ["#70AD47", "#FFC000", "#ED7D31", "#C00000", "#999999"]
        values = [levels.get(l, 0) for l in order]
        used_order = [l for l in order if levels.get(l, 0) > 0]
        used_values = [levels.get(l, 0) for l in used_order]
        used_colors = [colors[i] for i, l in enumerate(order) if levels.get(l, 0) > 0]

        fig, ax = plt.subplots(figsize=(8, 5))
        bars = ax.bar(used_order, used_values, color=used_colors)
        ax.set_xlabel("Relevance Level")
        ax.set_ylabel("Number of Records")
        ax.set_title("Relevance Level Distribution")
        for bar, val in zip(bars, used_values):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
                    str(val), ha="center", fontsize=10)

        filepath = out_dir / "relevance_level_distribution.png"
        fig.savefig(filepath)
        plt.close(fig)
        self.logger.info(f"Saved: {filepath}")
        return filepath

    def plot_document_types(
        self, records: List[Dict[str, Any]], out_dir: Path
    ) -> Path:
        """Horizontal bar chart: document type distribution."""
        doc_types = Counter(
            (r.get("document_type") or "unknown").strip() for r in records
        )
        sorted_types = doc_types.most_common(10)

        fig, ax = plt.subplots(figsize=(8, 5))
        labels = [d[0][:30] for d in sorted_types]
        values = [d[1] for d in sorted_types]
        ax.barh(labels, values, color="#8FAAE0")
        ax.set_xlabel("Number of Records")
        ax.set_title("Document Type Distribution (Top 10)")
        ax.xaxis.set_major_locator(plt.MaxNLocator(integer=True))

        filepath = out_dir / "document_type_distribution.png"
        fig.savefig(filepath)
        plt.close(fig)
        self.logger.info(f"Saved: {filepath}")
        return filepath

    def plot_oa_status(
        self, records: List[Dict[str, Any]], out_dir: Path
    ) -> Path:
        """Pie chart: open access status distribution."""
        oa = Counter(
            r.get("open_access_status", "unknown") for r in records
        )
        labels = []
        values = []
        colors = []
        color_map = {
            "open": "#70AD47",
            "closed": "#C00000",
            "no_doi": "#999999",
            "unknown": "#D9D9D9",
            "unchecked": "#BFBFBF",
        }
        for status in ["open", "closed", "no_doi", "unknown", "unchecked"]:
            if oa.get(status, 0) > 0:
                labels.append(status.replace("_", " ").title())
                values.append(oa[status])
                colors.append(color_map.get(status, "#999"))

        fig, ax = plt.subplots(figsize=(6, 6))
        ax.pie(values, labels=labels, autopct="%1.1f%%", colors=colors,
               startangle=90, pctdistance=0.85)
        ax.set_title("Open Access Status Distribution")

        filepath = out_dir / "open_access_status_distribution.png"
        fig.savefig(filepath)
        plt.close(fig)
        self.logger.info(f"Saved: {filepath}")
        return filepath

    def plot_journal_distribution(
        self, records: List[Dict[str, Any]], out_dir: Path
    ) -> Path:
        """Horizontal bar chart: top 20 journals."""
        journals = Counter(
            (r.get("journal") or "Unknown").strip()[:60] for r in records
        )
        top = journals.most_common(20)

        fig, ax = plt.subplots(figsize=(9, 6))
        labels = [j[0] for j in reversed(top)]
        values = [j[1] for j in reversed(top)]
        ax.barh(labels, values, color="#4472C4")
        ax.set_xlabel("Number of Records")
        ax.set_title("Journal Distribution (Top 20)")
        ax.xaxis.set_major_locator(plt.MaxNLocator(integer=True))

        filepath = out_dir / "journal_distribution_top20.png"
        fig.savefig(filepath)
        plt.close(fig)
        self.logger.info(f"Saved: {filepath}")
        return filepath

    def build_descriptive_stats(
        self, records: List[Dict[str, Any]], project_dir: Path
    ) -> Path:
        """Build descriptive_statistics.xlsx with multiple sheets."""
        if pd is None:
            self.logger.warning("pandas not available")
            return Path(".")

        filepath = project_dir / "06_analysis" / "descriptive_statistics.xlsx"
        filepath.parent.mkdir(parents=True, exist_ok=True)

        with pd.ExcelWriter(filepath, engine="openpyxl") as writer:
            # Overview
            overview = pd.DataFrame([
                ("Total Records", len(records)),
                ("Year Range", self._year_range(records)),
                ("Source Databases", len(set(r.get("source_database", "") for r in records))),
                ("OA Available", sum(1 for r in records if r.get("open_access_status") == "open")),
                ("Average Relevance Score", self._avg_score(records)),
                ("High Relevance", sum(1 for r in records if r.get("Relevance_Level") == "high")),
                ("Medium Relevance", sum(1 for r in records if r.get("Relevance_Level") == "medium")),
                ("Low Relevance", sum(1 for r in records if r.get("Relevance_Level") == "low")),
            ], columns=["Metric", "Value"])
            overview.to_excel(writer, sheet_name="Overview", index=False)

            # Year distribution
            years = [(int(r.get("year")), 1) for r in records
                     if r.get("year") and isinstance(r.get("year"), (int, float))]
            yc = Counter(y for y, _ in years)
            df_years = pd.DataFrame(
                [{"Year": y, "Count": c} for y, c in sorted(yc.items())]
            )
            df_years.to_excel(writer, sheet_name="Year_Distribution", index=False)

            # Source distribution
            sources = Counter(r.get("source_database", "unknown") for r in records)
            df_src = pd.DataFrame(
                [{"Source": k, "Count": v} for k, v in sources.most_common()]
            )
            df_src.to_excel(writer, sheet_name="Source_Distribution", index=False)

            # Relevance distribution
            rel = Counter(r.get("Relevance_Level", "unscored") for r in records)
            df_rel = pd.DataFrame(
                [{"Level": k, "Count": v} for k, v in rel.most_common()]
            )
            df_rel.to_excel(writer, sheet_name="Relevance_Distribution", index=False)

            # OA status
            oa = Counter(r.get("open_access_status", "unknown") for r in records)
            df_oa = pd.DataFrame(
                [{"Status": k, "Count": v} for k, v in oa.most_common()]
            )
            df_oa.to_excel(writer, sheet_name="OA_Status", index=False)

        self.logger.info(f"Descriptive statistics saved: {filepath}")
        return filepath

    def _year_range(self, records: List[Dict]) -> str:
        years = [
            int(r["year"]) for r in records
            if r.get("year") and isinstance(r.get("year"), (int, float))
        ]
        return f"{min(years)}-{max(years)}" if years else "N/A"

    def _avg_score(self, records: List[Dict]) -> float:
        scores = [
            r["Relevance_Score"] for r in records
            if isinstance(r.get("Relevance_Score"), (int, float))
        ]
        return round(sum(scores) / len(scores), 1) if scores else 0.0
