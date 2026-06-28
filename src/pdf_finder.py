"""
PDF finder module for Design Review Workflow.
Discovers open access PDFs via Unpaywall and other sources.
Does NOT download PDFs by default - only records links.
"""

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional


class PDFFinder:
    """Finds open access PDF links for literature records.

    Uses:
    - Unpaywall API for OA status
    - Semantic Scholar OA links
    - Direct DOI resolution

    IMPORTANT:
    - Only records URLs, does NOT download by default
    - Respects publisher paywalls
    - Does not bypass institutional access controls
    """

    def __init__(self):
        self.logger = logging.getLogger("DesignReview.PDFFinder")
        self.stats = {
            "total_checked": 0,
            "open_access": 0,
            "closed": 0,
            "no_doi": 0,
            "error": 0,
            "previously_known": 0,
            "unchecked": 0,
        }

    def check_oa_status(
        self, records: List[Dict[str, Any]], unpaywall_email: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Check open access status for a list of records.

        Args:
            records: List of standardized metadata dicts
            unpaywall_email: Email for Unpaywall API access

        Returns:
            Records with updated open_access_status and pdf_url fields
        """
        self.logger.info(f"Checking OA status for {len(records)} records...")

        for record in records:
            self.stats["total_checked"] += 1
            doi = record.get("doi", "")

            if not doi:
                record["open_access_status"] = "no_doi"
                self.stats["no_doi"] += 1
                continue

            current_status = record.get("open_access_status", "unknown")

            # If we already have a real OA PDF URL from source, keep it
            if current_status == "open" and record.get("pdf_url"):
                self.stats["open_access"] += 1
                continue

            # If status was already determined by source API (e.g., Semantic Scholar)
            if current_status in ("open", "closed"):
                if current_status == "open":
                    self.stats["open_access"] += 1
                else:
                    self.stats["closed"] += 1
                if not unpaywall_email:
                    continue

            # If no Unpaywall email, mark as unchecked
            if not unpaywall_email:
                record["open_access_status"] = current_status if current_status in ("open", "closed") else "unchecked"
                self.stats["unchecked"] += 1
                continue

            # Try Unpaywall
            try:
                oa_info = self._query_unpaywall(doi, unpaywall_email)
                record["open_access_status"] = (
                    "open" if oa_info.get("is_oa") else "closed"
                )
                record["oa_status_detail"] = oa_info.get("oa_status_detail", "")
                record["oa_host_type"] = oa_info.get("oa_host_type", "")
                record["oa_license"] = oa_info.get("oa_license", "")
                record["oa_landing_page_url"] = oa_info.get("oa_landing_page_url", "")
                if oa_info.get("is_oa"):
                    self.stats["open_access"] += 1
                    if oa_info.get("pdf_url") and not record.get("pdf_url"):
                        record["pdf_url"] = oa_info["pdf_url"]
                else:
                    self.stats["closed"] += 1
            except Exception as e:
                self.logger.warning(f"OA check failed for {doi}: {e}")
                self.stats["error"] += 1

        self.logger.info(
            f"OA check complete: {self.stats['open_access']} open, "
            f"{self.stats['closed']} closed, {self.stats['no_doi']} no DOI, "
            f"{self.stats['unchecked']} unchecked"
        )
        return records

    def _query_unpaywall(
        self, doi: str, email: str
    ) -> Dict[str, Any]:
        """Query Unpaywall API for a single DOI.

        Args:
            doi: DOI string
            email: Unpaywall email

        Returns:
            Dict with is_oa, pdf_url, oa_status
        """
        import requests

        url = f"https://api.unpaywall.org/v2/{doi}"
        params = {"email": email}

        resp = requests.get(url, params=params, timeout=15)
        if resp.status_code == 404:
            return {"is_oa": False, "pdf_url": "", "oa_status": "closed"}

        resp.raise_for_status()
        data = resp.json()

        is_oa = data.get("is_oa", False)
        result = {
            "is_oa": is_oa,
            "oa_status": data.get("oa_status", "closed"),
            "oa_status_detail": data.get("oa_status", "closed"),
            "oa_host_type": "",
            "oa_license": "",
            "oa_landing_page_url": "",
        }

        if is_oa:
            best = data.get("best_oa_location", {}) or {}
            result["pdf_url"] = best.get("url_for_pdf", "")
            result["oa_host_type"] = best.get("host_type", "")
            result["oa_license"] = best.get("license", "")
            result["oa_landing_page_url"] = best.get("url_for_landing_page", "")

        return result

    def generate_report(self) -> Dict[str, Any]:
        """Generate OA status report."""
        total = max(self.stats["total_checked"], 1)
        return {
            "oa_report": {
                "total_checked": self.stats["total_checked"],
                "open_access_count": self.stats["open_access"],
                "closed_count": self.stats["closed"],
                "no_doi_count": self.stats["no_doi"],
                "error_count": self.stats["error"],
                "oa_rate": f"{self.stats['open_access'] / total * 100:.1f}%",
            }
        }

    def save_oa_report(self, project_dir: Path):
        """Save OA status report to project directory."""
        filepath = project_dir / "04_pdfs" / "oa_status_report.md"
        report = self.generate_report()["oa_report"]

        content = f"""# Open Access Status Report

- **Total checked**: {report['total_checked']}
- **Open Access**: {report['open_access_count']} ({report['oa_rate']})
- **Paywalled**: {report['closed_count']}
- **No DOI**: {report['no_doi_count']}
- **Error**: {report['error_count']}

## Note
PDFs were NOT automatically downloaded.
Open access PDF URLs are saved in the literature matrix.
To download OA PDFs, enable the download_pdf parameter.
"""
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        self.logger.info(f"Saved OA report: {filepath}")


    def download_oa_pdfs(
        self,
        records: List[Dict[str, Any]],
        output_dir: Path,
        max_downloads: int = 50,
    ) -> Dict[str, int]:
        """Download open access PDFs for records with valid pdf_url.

        Only downloads if open_access_status == 'open' and pdf_url is present.
        Validates PDF header before saving. Skips existing files.

        Args:
            records: List of records with open_access_status and pdf_url
            output_dir: Directory to save PDFs
            max_downloads: Maximum number of PDFs to download

        Returns:
            Dict with download stats (attempted, succeeded, failed, skipped)
        """
        import requests

        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        stats = {"attempted": 0, "succeeded": 0, "failed": 0, "skipped": 0}

        for record in records:
            if stats["succeeded"] >= max_downloads:
                break

            oa_status = record.get("open_access_status", "")
            pdf_url = record.get("pdf_url", "")

            if oa_status != "open" or not pdf_url:
                stats["skipped"] += 1
                continue

            # Build filename from DOI or title
            doi = record.get("doi", "")
            if doi:
                safe_name = doi.replace("/", "_").replace("\\", "_")
            else:
                title = record.get("title", "unknown")
                safe_name = "".join(c if c.isalnum() or c in "._- " else "_" for c in title)[:80]

            filepath = output_dir / f"{safe_name}.pdf"

            if filepath.exists():
                self.logger.debug(f"PDF already exists, skipping: {filepath.name}")
                stats["skipped"] += 1
                continue

            stats["attempted"] += 1
            try:
                resp = requests.get(pdf_url, timeout=30, stream=True)
                resp.raise_for_status()

                # Validate PDF header
                header = resp.content[:5]
                if header != b"%PDF-":
                    self.logger.warning(f"Not a valid PDF (bad header): {pdf_url}")
                    stats["failed"] += 1
                    continue

                # Check file size (max 50MB)
                content = resp.content
                if len(content) > 50 * 1024 * 1024:
                    self.logger.warning(f"PDF too large ({len(content)} bytes): {pdf_url}")
                    stats["failed"] += 1
                    continue

                with open(filepath, "wb") as f:
                    f.write(content)
                stats["succeeded"] += 1
                self.logger.info(f"Downloaded OA PDF: {filepath.name}")

            except requests.exceptions.RequestException as e:
                self.logger.warning(f"Download failed for {pdf_url}: {e}")
                stats["failed"] += 1
            except Exception as e:
                self.logger.warning(f"Unexpected error downloading {pdf_url}: {e}")
                stats["failed"] += 1

        self.logger.info(
            f"OA PDF download complete: {stats['succeeded']} succeeded, "
            f"{stats['failed']} failed, {stats['skipped']} skipped"
        )
        return stats

    def save_unavailable_report(
        self,
        records: List[Dict[str, Any]],
        project_dir: Path,
    ) -> Path:
        """Save a report of records where full-text is not openly available.

        Lists records with closed/no_doi OA status for manual retrieval planning.

        Args:
            records: List of records
            project_dir: Project root directory

        Returns:
            Path to the saved report file
        """
        unavailable = [
            r for r in records
            if r.get("open_access_status") in ("closed", "no_doi", "unknown", "unchecked")
        ]

        filepath = project_dir / "04_pdfs" / "unavailable_fulltext_report.md"
        filepath.parent.mkdir(parents=True, exist_ok=True)

        lines = [
            "# Unavailable Full-Text Report",
            "",
            f"**Generated**: {__import__('datetime').datetime.now().isoformat()}",
            f"**Total unavailable**: {len(unavailable)}",
            "",
            "Records below are not openly accessible. Manual retrieval via",
            "institutional access or interlibrary loan may be required.",
            "",
            "| # | Title | DOI | Journal | Year | OA Status |",
            "|---|-------|-----|---------|------|-----------|",
        ]

        for i, r in enumerate(unavailable, 1):
            title = (r.get("title") or "Unknown")[:80]
            doi = r.get("doi", "")
            journal = (r.get("journal") or "")[:40]
            year = r.get("year", "")
            status = r.get("open_access_status", "unknown")
            lines.append(f"| {i} | {title} | {doi} | {journal} | {year} | {status} |")

        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        self.logger.info(f"Unavailable full-text report saved: {filepath}")
        return filepath
