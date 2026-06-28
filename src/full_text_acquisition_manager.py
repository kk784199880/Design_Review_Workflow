"""
Full-text acquisition manager for v0.4.5.
Legally queries OA sources in cascade to determine reading level per paper.

Cascade: Unpaywall → CORE → OpenAlex → Semantic Scholar → Crossref → Publisher
Stops at first success. Only uses open APIs and legal sources.
No paywall bypass, no Sci-Hub, no batch database PDF downloading.
"""

import logging
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd


class FullTextAcquisitionManager:
    """Determines legal full-text availability for literature records.

    Each record in ai_reading_pool is classified into one of:
    - full_text_downloaded: OA PDF successfully downloaded
    - full_text_url_available: OA full-text URL found (not downloaded)
    - abstract_only: only abstract is legally available
    - metadata_only: no abstract or full text available through legal means
    - inaccessible_full_text: full text exists but behind a paywall
    - excluded_due_to_no_evidence: record excluded from AI reading entirely
    """

    SOURCES = [
        "unpaywall",
        "core",
        "openalex",
        "semantic_scholar",
        "crossref",
        "publisher",
    ]

    def __init__(self, project_dir: Path, unpaywall_email: Optional[str] = None):
        self.project_dir = Path(project_dir)
        self.unpaywall_email = unpaywall_email
        self.logger = logging.getLogger("DesignReview.FullTextAcquisition")

        self.stats = {
            "total": 0,
            "full_text_url_available": 0,
            "abstract_only": 0,
            "metadata_only": 0,
            "inaccessible_full_text": 0,
            "excluded": 0,
            "errors": 0,
            "by_source": {s: 0 for s in self.SOURCES},
        }

    # ------------------------------------------------------------------
    # Main entry point
    # ------------------------------------------------------------------

    def run_full_acquisition(
        self, records: List[Dict[str, Any]], download_oa: bool = False
    ) -> List[Dict[str, Any]]:
        """Run full acquisition cascade on all records.

        Args:
            records: List of metadata dicts (from ai_reading_pool.xlsx)
            download_oa: If True, attempt to download OA PDFs (default False — URLs only)

        Returns:
            Records with full_text_acquisition_status, full_text_source,
            ai_reading_level, and pdf_url fields updated.
        """
        self.stats["total"] = len(records)
        self.logger.info(
            f"Starting full-text acquisition for {len(records)} records..."
        )

        for i, record in enumerate(records):
            doi = record.get("doi", "")
            title = record.get("title", "")

            if not doi:
                record["full_text_acquisition_status"] = "metadata_only"
                record["full_text_source"] = "none"
                record["ai_reading_level"] = self._determine_reading_level(record)
                self.stats["metadata_only"] += 1
                continue

            try:
                result = self._run_cascade(doi, title)
                record["full_text_acquisition_status"] = result["status"]
                record["full_text_source"] = result["source"]

                if result.get("pdf_url"):
                    if not record.get("pdf_url"):
                        record["pdf_url"] = result["pdf_url"]
                    if not record.get("oa_landing_page_url"):
                        record["oa_landing_page_url"] = result.get("landing_page_url", "")

                # Update reading level based on acquisition result
                record["ai_reading_level"] = self._determine_reading_level(record)

                # Update stats
                status = result["status"]
                if status in self.stats:
                    self.stats[status] += 1

            except Exception as e:
                self.logger.warning(f"Acquisition error for {doi}: {e}")
                record["full_text_acquisition_status"] = "metadata_only"
                record["full_text_source"] = "none"
                record["ai_reading_level"] = "metadata_only"
                self.stats["errors"] += 1

            # Rate limiting between records
            if i > 0 and i % 10 == 0:
                time.sleep(1.0)

            if (i + 1) % 25 == 0:
                self.logger.info(
                    f"  Acquisition progress: {i + 1}/{len(records)}"
                )

        self.logger.info(
            f"Acquisition complete: "
            f"{self.stats['full_text_url_available']} full-text, "
            f"{self.stats['abstract_only']} abstract-only, "
            f"{self.stats['metadata_only']} metadata-only, "
            f"{self.stats['inaccessible_full_text']} inaccessible, "
            f"{self.stats['excluded']} excluded, "
            f"{self.stats['errors']} errors"
        )

        if download_oa:
            self._batch_download_oa_pdfs(records)

        return records

    # ------------------------------------------------------------------
    # Cascade
    # ------------------------------------------------------------------

    def _run_cascade(self, doi: str, title: str) -> Dict[str, Any]:
        """Run the acquisition cascade for a single DOI.

        Returns dict with: status, source, pdf_url, landing_page_url
        """
        # 1. Unpaywall
        if self.unpaywall_email:
            result = self._query_unpaywall(doi)
            if result.get("is_oa"):
                self.stats["by_source"]["unpaywall"] += 1
                return {
                    "status": "full_text_url_available",
                    "source": "unpaywall",
                    "pdf_url": result.get("pdf_url", ""),
                    "landing_page_url": result.get("landing_page_url", ""),
                }

        # 2. CORE
        result = self._query_core(doi)
        if result.get("full_text_available"):
            self.stats["by_source"]["core"] += 1
            return {
                "status": "full_text_url_available",
                "source": "core",
                "pdf_url": result.get("pdf_url", ""),
                "landing_page_url": result.get("landing_page_url", ""),
            }

        # 3. OpenAlex
        result = self._query_openalex(doi)
        if result.get("is_oa"):
            self.stats["by_source"]["openalex"] += 1
            return {
                "status": "full_text_url_available",
                "source": "openalex",
                "pdf_url": result.get("pdf_url", ""),
                "landing_page_url": result.get("landing_page_url", ""),
            }

        # 4. Semantic Scholar
        result = self._query_semantic_scholar(doi)
        if result.get("is_oa"):
            self.stats["by_source"]["semantic_scholar"] += 1
            return {
                "status": "full_text_url_available",
                "source": "semantic_scholar",
                "pdf_url": result.get("pdf_url", ""),
                "landing_page_url": result.get("landing_page_url", ""),
            }

        # 5. Crossref
        result = self._query_crossref(doi)
        if result.get("is_oa"):
            self.stats["by_source"]["crossref"] += 1
            return {
                "status": "full_text_url_available",
                "source": "crossref",
                "pdf_url": result.get("pdf_url", ""),
                "landing_page_url": result.get("landing_page_url", ""),
            }

        # 6. Publisher landing page check
        result = self._check_publisher_landing(doi)
        if result.get("is_oa"):
            self.stats["by_source"]["publisher"] += 1
            return {
                "status": "full_text_url_available",
                "source": "publisher",
                "pdf_url": result.get("pdf_url", ""),
                "landing_page_url": result.get("landing_page_url", ""),
            }

        # No full text found through legal channels
        return {
            "status": "metadata_only",
            "source": "none",
            "pdf_url": "",
            "landing_page_url": "",
        }

    # ------------------------------------------------------------------
    # Source-specific queries
    # ------------------------------------------------------------------

    def _query_unpaywall(self, doi: str) -> Dict[str, Any]:
        """Query Unpaywall API. Returns is_oa, pdf_url, landing_page_url."""
        import requests

        url = f"https://api.unpaywall.org/v2/{doi}"
        params = {"email": self.unpaywall_email}

        try:
            resp = requests.get(url, params=params, timeout=15)
            if resp.status_code == 404:
                return {"is_oa": False}
            resp.raise_for_status()
            data = resp.json()

            is_oa = data.get("is_oa", False)
            result = {"is_oa": is_oa}

            if is_oa:
                best = data.get("best_oa_location", {}) or {}
                result["pdf_url"] = best.get("url_for_pdf", "")
                result["landing_page_url"] = best.get("url_for_landing_page", "")
                result["host_type"] = best.get("host_type", "")
                result["license"] = best.get("license", "")

            return result
        except Exception as e:
            self.logger.debug(f"Unpaywall query failed for {doi}: {e}")
            return {"is_oa": False}

    def _query_core(self, doi: str) -> Dict[str, Any]:
        """Query CORE API (free, no API key required)."""
        import requests

        url = f"https://api.core.ac.uk/v3/search/works"
        params = {"doi": doi, "limit": 1}

        try:
            resp = requests.get(url, params=params, timeout=15)
            if resp.status_code != 200:
                return {"full_text_available": False}
            data = resp.json()
            results = data.get("results", [])
            if not results:
                return {"full_text_available": False}

            work = results[0]
            ft_links = work.get("fullTextIdentifier", "") or work.get("downloadUrl", "")
            has_full_text = bool(ft_links)

            return {
                "full_text_available": has_full_text,
                "pdf_url": ft_links if isinstance(ft_links, str) else "",
                "landing_page_url": work.get("sourceFulltextUrls", [""])[0]
                if work.get("sourceFulltextUrls")
                else "",
            }
        except Exception as e:
            self.logger.debug(f"CORE query failed for {doi}: {e}")
            return {"full_text_available": False}

    def _query_openalex(self, doi: str) -> Dict[str, Any]:
        """Query OpenAlex API (free, no API key required)."""
        import requests

        url = f"https://api.openalex.org/works/doi:{doi}"

        try:
            resp = requests.get(url, timeout=15)
            if resp.status_code != 200:
                return {"is_oa": False}
            data = resp.json()

            primary = data.get("primary_location", {}) or {}
            is_oa = primary.get("is_oa", False)
            result = {"is_oa": is_oa}

            if is_oa:
                result["pdf_url"] = primary.get("pdf_url", "")
                result["landing_page_url"] = primary.get("landing_page_url", "")

            # Also check best_oa_location
            best_oa = data.get("best_oa_location", {}) or {}
            if best_oa.get("is_oa"):
                result["is_oa"] = True
                if not result.get("pdf_url"):
                    result["pdf_url"] = best_oa.get("pdf_url", "")
                if not result.get("landing_page_url"):
                    result["landing_page_url"] = best_oa.get("landing_page_url", "")

            return result
        except Exception as e:
            self.logger.debug(f"OpenAlex query failed for {doi}: {e}")
            return {"is_oa": False}

    def _query_semantic_scholar(self, doi: str) -> Dict[str, Any]:
        """Query Semantic Scholar API (free, no API key required)."""
        import requests

        url = f"https://api.semanticscholar.org/graph/v1/paper/DOI:{doi}"
        params = {"fields": "isOpenAccess,openAccessPdf,externalIds"}

        try:
            resp = requests.get(url, params=params, timeout=15)
            if resp.status_code != 200:
                return {"is_oa": False}
            data = resp.json()

            is_oa = data.get("isOpenAccess", False)
            result = {"is_oa": is_oa}

            if is_oa:
                oa_pdf = data.get("openAccessPdf", {}) or {}
                result["pdf_url"] = oa_pdf.get("url", "")
                result["landing_page_url"] = ""

            return result
        except Exception as e:
            self.logger.debug(f"Semantic Scholar query failed for {doi}: {e}")
            return {"is_oa": False}

    def _query_crossref(self, doi: str) -> Dict[str, Any]:
        """Query Crossref API for license info (free, no API key required)."""
        import requests

        url = f"https://api.crossref.org/works/{doi}"

        try:
            resp = requests.get(url, timeout=15)
            if resp.status_code != 200:
                return {"is_oa": False}
            data = resp.json()
            work = data.get("message", {})

            # Check license for OA indicators
            license_list = work.get("license", [])
            is_oa = False
            for lic in license_list:
                url_lic = lic.get("URL", "").lower()
                if any(
                    tag in url_lic
                    for tag in ["creativecommons", "cc-by", "open-access", "openaccess"]
                ):
                    is_oa = True
                    break

            # Check for link to full-text
            links = work.get("link", []) or []
            pdf_url = ""
            landing_page_url = ""
            for link in links:
                if link.get("content-type") == "application/pdf":
                    pdf_url = link.get("URL", "")
                elif link.get("content-type") in ("text/html", "unspecified"):
                    landing_page_url = link.get("URL", "")

            return {
                "is_oa": is_oa or bool(pdf_url),
                "pdf_url": pdf_url,
                "landing_page_url": landing_page_url,
            }
        except Exception as e:
            self.logger.debug(f"Crossref query failed for {doi}: {e}")
            return {"is_oa": False}

    def _check_publisher_landing(self, doi: str) -> Dict[str, Any]:
        """Check publisher landing page via DOI resolution for OA indicators."""
        import requests

        doi_url = f"https://doi.org/{doi}"

        try:
            resp = requests.head(doi_url, timeout=15, allow_redirects=True)
            final_url = resp.url

            # Check for common OA patterns in the final URL or headers
            is_oa = False
            url_lower = final_url.lower()
            oa_patterns = [
                "/pmc/articles/",  # PubMed Central
                "doaj.org",  # DOAJ
                "arxiv.org",
                "researchgate.net/publication",
                "ssrn.com",
                "preprints.org",
                "/oa/",
                "/open-access/",
            ]
            if any(pattern in url_lower for pattern in oa_patterns):
                is_oa = True

            return {
                "is_oa": is_oa,
                "pdf_url": "",
                "landing_page_url": final_url if is_oa else "",
            }
        except Exception as e:
            self.logger.debug(f"Publisher landing check failed for {doi}: {e}")
            return {"is_oa": False}

    # ------------------------------------------------------------------
    # Classification helpers
    # ------------------------------------------------------------------

    def _determine_reading_level(self, record: Dict[str, Any]) -> str:
        """Determine ai_reading_level based on acquisition status and metadata.

        Returns: full_text | abstract_only | metadata_only
        """
        status = record.get("full_text_acquisition_status", "unchecked")
        has_abstract = bool(
            record.get("abstract") and len(str(record["abstract"])) >= 50
        )

        if status in ("full_text_downloaded", "full_text_url_available"):
            return "full_text"
        elif has_abstract:
            return "abstract_only"
        else:
            return "metadata_only"

    # ------------------------------------------------------------------
    # Report generation
    # ------------------------------------------------------------------

    def build_acquisition_report(self) -> pd.DataFrame:
        """Build summary DataFrame of acquisition results."""
        return pd.DataFrame(
            [
                {"指标": "文献总数", "值": self.stats["total"]},
                {"指标": "全文链接可用", "值": self.stats["full_text_url_available"]},
                {"指标": "仅摘要可用", "值": self.stats["abstract_only"]},
                {"指标": "仅元数据可用", "值": self.stats["metadata_only"]},
                {"指标": "全文无法获取", "值": self.stats["inaccessible_full_text"]},
                {"指标": "已排除", "值": self.stats["excluded"]},
                {"指标": "查询错误", "值": self.stats["errors"]},
                {"指标": "Unpaywall来源", "值": self.stats["by_source"]["unpaywall"]},
                {"指标": "CORE来源", "值": self.stats["by_source"]["core"]},
                {"指标": "OpenAlex来源", "值": self.stats["by_source"]["openalex"]},
                {
                    "指标": "Semantic Scholar来源",
                    "值": self.stats["by_source"]["semantic_scholar"],
                },
                {"指标": "Crossref来源", "值": self.stats["by_source"]["crossref"]},
                {"指标": "出版社页面来源", "值": self.stats["by_source"]["publisher"]},
            ]
        )

    def save_acquisition_report(self, output_path: Optional[Path] = None) -> Path:
        """Save acquisition report as Excel to project directory."""
        if output_path is None:
            output_path = (
                self.project_dir
                / "10_ai_reading"
                / "full_text_acquisition_report.xlsx"
            )
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df = self.build_acquisition_report()
        df.to_excel(output_path, index=False)
        self.logger.info(f"Acquisition report saved to {output_path}")
        return output_path

    def save_acquisition_results(
        self, records: List[Dict[str, Any]], output_path: Optional[Path] = None
    ) -> Path:
        """Save detailed per-record acquisition results as Excel."""
        if output_path is None:
            output_path = (
                self.project_dir
                / "10_ai_reading"
                / "full_text_acquisition_results.xlsx"
            )
        output_path.parent.mkdir(parents=True, exist_ok=True)

        rows = []
        for r in records:
            rows.append(
                {
                    "title": r.get("title", ""),
                    "year": r.get("year", ""),
                    "doi": r.get("doi", ""),
                    "journal": r.get("journal", ""),
                    "full_text_acquisition_status": r.get(
                        "full_text_acquisition_status", ""
                    ),
                    "full_text_source": r.get("full_text_source", ""),
                    "ai_reading_level": r.get("ai_reading_level", ""),
                    "oa_pdf_url": r.get("pdf_url", ""),
                    "oa_landing_page_url": r.get("oa_landing_page_url", ""),
                    "citation_count": r.get("citation_count", 0),
                    "ai_reading_priority": r.get("ai_reading_priority", ""),
                }
            )

        df = pd.DataFrame(rows)
        df.to_excel(output_path, index=False)
        self.logger.info(f"Acquisition results saved to {output_path}")
        return output_path

    # ------------------------------------------------------------------
    # Optional OA PDF download (only legal OA PDFs)
    # ------------------------------------------------------------------

    def _batch_download_oa_pdfs(self, records: List[Dict[str, Any]]) -> int:
        """Download OA PDFs for records with legal URLs. Returns download count."""
        import requests

        pdf_dir = self.project_dir / "04_pdfs" / "oa_downloads"
        pdf_dir.mkdir(parents=True, exist_ok=True)

        downloaded = 0
        for record in records:
            status = record.get("full_text_acquisition_status", "")
            if status not in ("full_text_downloaded", "full_text_url_available"):
                continue

            pdf_url = record.get("pdf_url", "")
            if not pdf_url:
                continue

            try:
                resp = requests.get(pdf_url, timeout=60, stream=True)
                if resp.status_code == 200:
                    # Generate filename from title or DOI
                    doi = record.get("doi", "unknown")
                    safe_name = doi.replace("/", "_").replace("\\", "_")
                    filepath = pdf_dir / f"{safe_name}.pdf"
                    with open(filepath, "wb") as f:
                        for chunk in resp.iter_content(chunk_size=8192):
                            f.write(chunk)
                    record["full_text_acquisition_status"] = "full_text_downloaded"
                    downloaded += 1
                    self.logger.info(f"Downloaded: {filepath.name}")
            except Exception as e:
                self.logger.warning(
                    f"Failed to download PDF for {record.get('doi', '?')}: {e}"
                )

        self.logger.info(f"Downloaded {downloaded} OA PDFs")
        return downloaded
