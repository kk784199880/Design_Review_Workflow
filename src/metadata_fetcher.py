"""
Metadata fetcher for Design Review Workflow.
Fetches literature metadata from open academic databases.
"""

import json
import logging
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

try:
    import pandas as pd
except ImportError:
    pd = None

from .config_loader import get_config
from .utils import STANDARD_FIELDS, ensure_dir, save_json, timestamp, normalize_doi as _normalize_doi


def _reconstruct_abstract(inverted_index: dict) -> str:
    """Reconstruct abstract text from OpenAlex inverted_index format.

    Args:
        inverted_index: Dict mapping words to list of positions

    Returns:
        Reconstructed abstract text, or empty string if invalid
    """
    if not inverted_index or not isinstance(inverted_index, dict):
        return ""

    try:
        word_positions = []
        for word, positions in inverted_index.items():
            for pos in positions:
                word_positions.append((pos, word))

        word_positions.sort(key=lambda x: x[0])
        return " ".join(word for _, word in word_positions)
    except Exception:
        return ""


class MetadataFetcher:
    """Fetches literature metadata from multiple academic databases.

    Supported sources:
    - OpenAlex (free, no API key)
    - Crossref (free polite pool)
    - Semantic Scholar (free tier)
    - Unpaywall (email required for OA status)
    - Local Import (user-provided files)
    """

    def __init__(self):
        self.config = get_config()
        self.logger = logging.getLogger("DesignReview.MetadataFetcher")
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": "DesignReviewWorkflow/1.0 (mailto:{}; research tool)".format(
                    self.config.unpaywall_email or "researcher@institution.edu"
                )
            }
        )

    # ------------------------------------------------------------------
    # OpenAlex
    # ------------------------------------------------------------------

    def fetch_openalex(
        self,
        query: str,
        max_results: int = None,
        project_dir: Optional[Path] = None,
        start_year: int = None,
        end_year: int = None,
    ) -> List[Dict[str, Any]]:
        """Fetch metadata from OpenAlex API.

        Args:
            query: Search query string (max ~500 chars for OpenAlex)
            max_results: Max results to return
            project_dir: Optional project dir for saving raw data
            start_year: Filter by publication year start
            end_year: Filter by publication year end

        Returns:
            List of standardized metadata dicts
        """
        if max_results is None:
            max_results = self.config.max_results_per_source

        self.logger.info(f"Fetching from OpenAlex: {query[:100]}...")
        results = []

        try:
            url = "https://api.openalex.org/works"

            # Build filter string for dates and type
            filters = []
            if start_year:
                filters.append(f"from_publication_date:{start_year}-01-01")
            if end_year:
                filters.append(f"to_publication_date:{end_year}-12-31")

            params = {
                "search": query[:500],  # OpenAlex has a ~500 char search limit
                "per_page": min(max_results, 200),
                "sort": "cited_by_count:desc",
            }
            if filters:
                params["filter"] = ",".join(filters)

            resp = self.session.get(
                url, params=params, timeout=self.config.request_timeout
            )
            resp.raise_for_status()
            data = resp.json()

            raw_results = data.get("results", [])
            self.logger.info(f"OpenAlex returned {len(raw_results)} results")

            for item in raw_results[:max_results]:
                standardized = self._standardize_openalex(item)
                if standardized:
                    results.append(standardized)

        except requests.exceptions.RequestException as e:
            self.logger.error(f"OpenAlex fetch failed: {e}")

        except Exception as e:
            self.logger.error(f"OpenAlex processing error: {e}")

        # Save raw data
        if project_dir and results:
            raw_path = project_dir / "02_metadata_raw" / "openalex_raw.json"
            save_json(results, raw_path, self.logger)

        return results

    def _standardize_openalex(self, item: Dict) -> Optional[Dict[str, Any]]:
        """Convert OpenAlex record to standard format."""
        try:
            # Extract authors
            authors = []
            for authorship in item.get("authorships", []):
                author = authorship.get("author", {})
                name = author.get("display_name", "")
                if name:
                    authors.append(name)

            # Extract and normalize DOI
            doi = _normalize_doi(item.get("doi", ""))

            # Extract year
            year = item.get("publication_year")

            # Journal info
            primary_location = item.get("primary_location", {}) or {}
            source = primary_location.get("source", {}) or {}
            journal = source.get("display_name", "")

            # Abstract - try inverted_index first, then plain text
            abstract = ""
            inverted_abstract = item.get("abstract_inverted_index")
            if inverted_abstract:
                abstract = _reconstruct_abstract(inverted_abstract)
            if not abstract:
                abstract = item.get("abstract", "")

            # Open access
            oa = item.get("open_access", {}) or {}
            oa_status = oa.get("oa_status", "unknown")
            pdf_url = oa.get("oa_url", "")

            # Keywords (OpenAlex concepts)
            concepts = item.get("concepts", [])
            keywords = [c.get("display_name", "") for c in concepts[:10]]

            # Document type
            doc_type = item.get("type", "")
            # Convert Crossref type to more readable
            type_map = {
                "journal-article": "Journal Article",
                "article": "Journal Article",
                "proceedings-article": "Conference Paper",
                "book-chapter": "Book Chapter",
                "book": "Book",
                "dissertation": "Dissertation",
            }
            doc_type = type_map.get(doc_type, doc_type)

            # Construct URL
            work_id = item.get("id", "")
            source_url = f"https://doi.org/{doi}" if doi else work_id

            return {
                "title": item.get("title", ""),
                "authors": "; ".join(authors),
                "year": year if year else None,
                "journal": journal,
                "abstract": abstract,
                "keywords": "; ".join(keywords),
                "doi": doi,
                "url": work_id,
                "source_database": "OpenAlex",
                "citation_count": item.get("cited_by_count", 0),
                "open_access_status": oa_status,
                "pdf_url": pdf_url,
                "document_type": doc_type,
                "language": item.get("language", "en"),
                "retrieved_at": timestamp(),
                "source_url": source_url,
            }
        except Exception as e:
            self.logger.warning(f"OpenAlex standardization error: {e}")
            return None

    # ------------------------------------------------------------------
    # Crossref
    # ------------------------------------------------------------------

    def fetch_crossref(
        self,
        query: str,
        max_results: int = None,
        project_dir: Optional[Path] = None,
        start_year: int = None,
        end_year: int = None,
    ) -> List[Dict[str, Any]]:
        """Fetch metadata from Crossref API.

        Args:
            query: Search query string
            max_results: Max results to return
            project_dir: Optional project dir for saving raw data
            start_year: Filter by publication year start
            end_year: Filter by publication year end

        Returns:
            List of standardized metadata dicts
        """
        if max_results is None:
            max_results = self.config.max_results_per_source

        self.logger.info(f"Fetching from Crossref: {query[:100]}...")
        results = []

        try:
            url = "https://api.crossref.org/works"

            # Build filter string
            filter_parts = ["type:journal-article"]
            if start_year:
                filter_parts.append(f"from-pub-date:{start_year}-01-01")
            if end_year:
                filter_parts.append(f"until-pub-date:{end_year}-12-31")

            params = {
                "query": query,
                "rows": min(max_results, 100),
                "sort": "relevance",
                "filter": ",".join(filter_parts),
            }

            resp = self.session.get(
                url, params=params, timeout=self.config.request_timeout
            )
            resp.raise_for_status()
            data = resp.json()

            items = data.get("message", {}).get("items", [])
            self.logger.info(f"Crossref returned {len(items)} results")

            for item in items[:max_results]:
                standardized = self._standardize_crossref(item)
                if standardized:
                    results.append(standardized)

            # Polite delay for Crossref
            time.sleep(0.5)

        except requests.exceptions.RequestException as e:
            self.logger.error(f"Crossref fetch failed: {e}")
        except Exception as e:
            self.logger.error(f"Crossref processing error: {e}")

        if project_dir and results:
            raw_path = project_dir / "02_metadata_raw" / "crossref_raw.json"
            save_json(results, raw_path, self.logger)

        return results

    def _standardize_crossref(self, item: Dict) -> Optional[Dict[str, Any]]:
        """Convert Crossref record to standard format."""
        try:
            # Authors
            authors = []
            for author in item.get("author", []):
                given = author.get("given", "")
                family = author.get("family", "")
                name = f"{given} {family}".strip()
                if name:
                    authors.append(name)

            # Year
            issued = item.get("issued", {}) or {}
            date_parts = issued.get("date-parts", [[None]])[0]
            year = date_parts[0] if date_parts else None

            # DOI - normalize
            doi = _normalize_doi(item.get("DOI", ""))

            # Journal
            container = item.get("container-title", [""])
            journal = container[0] if container else ""

            # Abstract - clean HTML tags
            abstract = item.get("abstract", "")
            if abstract:
                import re
                abstract = re.sub(r"<[^>]+>", "", abstract)  # Remove HTML tags
                abstract = re.sub(r"&amp;", "&", abstract)
                abstract = re.sub(r"&lt;", "<", abstract)
                abstract = re.sub(r"&gt;", ">", abstract)
                abstract = re.sub(r"&quot;", '"', abstract)
                abstract = re.sub(r"\s+", " ", abstract).strip()

            # Keywords
            subject = item.get("subject", [])
            keywords = "; ".join(subject[:10])

            return {
                "title": (item.get("title", [""]) or [""])[0],
                "authors": "; ".join(authors),
                "year": year,
                "journal": journal,
                "abstract": abstract,
                "keywords": keywords,
                "doi": doi,
                "url": f"https://doi.org/{doi}" if doi else item.get("URL", ""),
                "source_database": "Crossref",
                "citation_count": item.get("is-referenced-by-count", 0),
                "open_access_status": "unknown",
                "pdf_url": item.get("link", [{}])[0].get("URL", "") if item.get("link") else "",
                "document_type": "Journal Article",
                "language": item.get("language", "en"),
                "retrieved_at": timestamp(),
                "source_url": f"https://doi.org/{doi}" if doi else item.get("URL", ""),
            }
        except Exception as e:
            self.logger.warning(f"Crossref standardization error: {e}")
            return None

    # ------------------------------------------------------------------
    # Semantic Scholar
    # ------------------------------------------------------------------

    def fetch_semantic_scholar(
        self,
        query: str,
        max_results: int = None,
        project_dir: Optional[Path] = None,
        start_year: int = None,
        end_year: int = None,
    ) -> List[Dict[str, Any]]:
        """Fetch metadata from Semantic Scholar API.

        NOTE: Free tier allows ~100 requests/5min without API key.
        With API key, rate increases to ~100 requests/sec.

        Args:
            query: Search query string
            max_results: Max results to return
            project_dir: Optional project dir for saving raw data
            start_year: Filter by publication year start
            end_year: Filter by publication year end

        Returns:
            List of standardized metadata dicts
        """
        if max_results is None:
            max_results = self.config.max_results_per_source

        self.logger.info(f"Fetching from Semantic Scholar: {query[:100]}...")
        results = []

        try:
            api_key = self.config.semantic_scholar_api_key
            headers = {}
            if api_key:
                headers["x-api-key"] = api_key

            url = "https://api.semanticscholar.org/graph/v1/paper/search"
            params = {
                "query": query,
                "limit": min(max_results, 100),
                "fields": "title,authors,year,abstract,externalIds,citationCount,"
                "openAccessPdf,publicationTypes,journal,publicationDate",
            }
            if start_year and end_year:
                params["year"] = f"{start_year}-{end_year}"
            elif start_year:
                params["year"] = f"{start_year}-"

            resp = self.session.get(
                url,
                params=params,
                headers=headers,
                timeout=self.config.request_timeout,
            )
            resp.raise_for_status()
            data = resp.json()

            raw_results = data.get("data", [])
            self.logger.info(f"Semantic Scholar returned {len(raw_results)} results")

            for item in raw_results[:max_results]:
                standardized = self._standardize_semantic_scholar(item)
                if standardized:
                    results.append(standardized)

        except requests.exceptions.RequestException as e:
            self.logger.error(f"Semantic Scholar fetch failed: {e}")
        except Exception as e:
            self.logger.error(f"Semantic Scholar processing error: {e}")

        if project_dir and results:
            raw_path = (
                project_dir / "02_metadata_raw" / "semantic_scholar_raw.json"
            )
            save_json(results, raw_path, self.logger)

        return results

    def _standardize_semantic_scholar(self, item: Dict) -> Optional[Dict[str, Any]]:
        """Convert Semantic Scholar record to standard format."""
        try:
            # Authors
            authors = []
            for author in item.get("authors", []):
                name = author.get("name", "")
                if name:
                    authors.append(name)

            # DOI — normalize
            external_ids = item.get("externalIds", {}) or {}
            doi = _normalize_doi(external_ids.get("DOI", ""))

            # Open access PDF
            oa_info = item.get("openAccessPdf", {}) or {}
            pdf_url = oa_info.get("url", "")
            oa_status = "open" if pdf_url else "unknown"

            # Journal
            journal_info = item.get("journal", {}) or {}
            journal = journal_info.get("name", "") if journal_info else ""

            # Source URL
            source_url = f"https://doi.org/{doi}" if doi else f"https://api.semanticscholar.org/{item.get('paperId', '')}"

            return {
                "title": item.get("title", ""),
                "authors": "; ".join(authors),
                "year": item.get("year"),
                "journal": journal,
                "abstract": item.get("abstract", ""),
                "keywords": "",  # S2 doesn't provide keywords directly
                "doi": doi,
                "url": f"https://doi.org/{doi}" if doi else "",
                "source_database": "Semantic Scholar",
                "citation_count": item.get("citationCount", 0),
                "open_access_status": oa_status,
                "pdf_url": pdf_url,
                "document_type": ", ".join(item.get("publicationTypes", []) or []),
                "language": "en",  # S2 primarily indexes English
                "retrieved_at": timestamp(),
                "source_url": source_url,
            }
        except Exception as e:
            self.logger.warning(f"Semantic Scholar standardization error: {e}")
            return None

    # ------------------------------------------------------------------
    # Unpaywall (OA status lookup)
    # ------------------------------------------------------------------

    def check_unpaywall(
        self, doi: str
    ) -> Dict[str, Any]:
        """Check Open Access status via Unpaywall API.

        Args:
            doi: DOI string

        Returns:
            Dict with open_access_status and oa_url fields
        """
        result = {
            "doi": doi,
            "open_access_status": "unknown",
            "oa_url": "",
            "checked_at": timestamp(),
        }

        email = self.config.unpaywall_email
        if not email:
            self.logger.debug(f"No Unpaywall email set, skipping DOI: {doi}")
            return result

        try:
            url = f"https://api.unpaywall.org/v2/{doi}"
            params = {"email": email}

            resp = self.session.get(
                url, params=params, timeout=self.config.request_timeout
            )

            if resp.status_code == 404:
                result["open_access_status"] = "closed"
                return result

            resp.raise_for_status()
            data = resp.json()

            is_oa = data.get("is_oa", False)
            result["open_access_status"] = "open" if is_oa else "closed"

            if is_oa:
                best_oa = data.get("best_oa_location", {}) or {}
                result["oa_url"] = best_oa.get("url_for_pdf", "")

        except requests.exceptions.RequestException as e:
            self.logger.error(f"Unpaywall lookup failed for {doi}: {e}")
        except Exception as e:
            self.logger.error(f"Unpaywall processing error for {doi}: {e}")

        return result

    # ------------------------------------------------------------------
    # Batch OA checking
    # ------------------------------------------------------------------

    def enrich_oa_status(
        self, records: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Enrich a list of records with Unpaywall OA status.

        Args:
            records: List of standardized metadata dicts

        Returns:
            Same list with open_access_status and pdf_url updated
        """
        for i, record in enumerate(records):
            doi = record.get("doi", "")
            if not doi:
                record["open_access_status"] = "no_doi"
                continue

            oa_info = self.check_unpaywall(doi)
            record["open_access_status"] = oa_info["open_access_status"]
            if oa_info["oa_url"] and not record.get("pdf_url"):
                record["pdf_url"] = oa_info["oa_url"]

            # Rate limiting for Unpaywall
            if i % 2 == 0 and i > 0:
                time.sleep(1.0)

        return records

    # ------------------------------------------------------------------
    # Local Import
    # ------------------------------------------------------------------

    def import_local(
        self,
        filepath: Path,
        format: str = "auto",
    ) -> List[Dict[str, Any]]:
        """Import metadata from local files.

        Supported formats: Excel (.xlsx), CSV, BibTeX (.bib), RIS (.ris), JSON

        Args:
            filepath: Path to import file
            format: 'auto' | 'excel' | 'csv' | 'bibtex' | 'ris' | 'json'

        Returns:
            List of standardized metadata dicts
        """
        filepath = Path(filepath)
        if not filepath.exists():
            self.logger.error(f"Import file not found: {filepath}")
            return []

        if format == "auto":
            format = self._detect_format(filepath)

        self.logger.info(f"Importing from {format}: {filepath}")

        if format == "excel":
            return self._import_excel(filepath)
        elif format == "csv":
            return self._import_csv(filepath)
        elif format in ("bibtex", "bib"):
            return self._import_bibtex(filepath)
        elif format == "ris":
            return self._import_ris(filepath)
        elif format == "json":
            return self._import_json(filepath)
        else:
            self.logger.error(f"Unsupported import format: {format}")
            return []

    def _detect_format(self, filepath: Path) -> str:
        """Detect import file format from extension."""
        ext = filepath.suffix.lower()
        mapping = {
            ".xlsx": "excel",
            ".xls": "excel",
            ".csv": "csv",
            ".bib": "bibtex",
            ".bibtex": "bibtex",
            ".ris": "ris",
            ".json": "json",
        }
        return mapping.get(ext, "unknown")

    def _import_excel(self, filepath: Path) -> List[Dict[str, Any]]:
        """Import from Excel file."""
        if pd is None:
            self.logger.error("pandas required for Excel import")
            return []
        try:
            df = pd.read_excel(filepath)
            records = []
            for _, row in df.iterrows():
                record = self._map_columns_to_standard(row.to_dict())
                record["source_database"] = "Local_Import"
                record["retrieved_at"] = timestamp()
                records.append(record)

            self.logger.info(f"Imported {len(records)} records from Excel")
            return records
        except ImportError:
            self.logger.error("pandas required for Excel import")
            return []
        except Exception as e:
            self.logger.error(f"Excel import error: {e}")
            return []

    def _import_csv(self, filepath: Path) -> List[Dict[str, Any]]:
        """Import from CSV file."""
        if pd is None:
            self.logger.error("pandas required for CSV import")
            return []
        try:
            df = pd.read_csv(filepath)
            records = []
            for _, row in df.iterrows():
                record = self._map_columns_to_standard(row.to_dict())
                record["source_database"] = "Local_Import"
                record["retrieved_at"] = timestamp()
                records.append(record)

            self.logger.info(f"Imported {len(records)} records from CSV")
            return records
        except ImportError:
            self.logger.error("pandas required for CSV import")
            return []
        except Exception as e:
            self.logger.error(f"CSV import error: {e}")
            return []

    def _import_bibtex(self, filepath: Path) -> List[Dict[str, Any]]:
        """Import from BibTeX file. Basic parser for common fields."""
        # Simple BibTeX parser - for production, use bibtexparser library
        records = []
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()

            # Naive BibTeX entry parser
            import re

            entries = re.split(r"@\w+\{", content)
            for entry in entries[1:]:  # Skip first split
                record = {}
                # Extract key
                key_match = re.match(r"([^,]+),", entry)
                if key_match:
                    record["bibtex_key"] = key_match.group(1)

                # Extract fields
                for field in STANDARD_FIELDS:
                    patterns = [
                        rf'{field}\s*=\s*["\{{]([^"\}}]+)["\}}]',
                        rf'{field}\s*=\s*(\S+)',
                    ]
                    for pattern in patterns:
                        match = re.search(pattern, entry, re.IGNORECASE)
                        if match:
                            record[field] = match.group(1).strip()
                            break

                record["source_database"] = "Local_Import"
                record["retrieved_at"] = timestamp()
                records.append(record)

            self.logger.info(f"Imported {len(records)} records from BibTeX")
        except Exception as e:
            self.logger.error(f"BibTeX import error: {e}")

        return records

    def _import_ris(self, filepath: Path) -> List[Dict[str, Any]]:
        """Import from RIS file. Basic parser."""
        records = []
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()

            import re

            entries = re.split(r"\nER\s*\n", content)
            for entry in entries:
                if not entry.strip():
                    continue

                record = self._parse_ris_entry(entry)
                record["source_database"] = "Local_Import"
                record["retrieved_at"] = timestamp()
                records.append(record)

            self.logger.info(f"Imported {len(records)} records from RIS")
        except Exception as e:
            self.logger.error(f"RIS import error: {e}")

        return records

    def _parse_ris_entry(self, entry: str) -> Dict[str, Any]:
        """Parse a single RIS entry."""
        import re

        record = {}
        ris_to_standard = {
            "TI": "title",
            "AU": "authors",
            "PY": "year",
            "JA": "journal",
            "JO": "journal",
            "AB": "abstract",
            "KW": "keywords",
            "DO": "doi",
            "UR": "url",
        }

        lines = entry.strip().split("\n")
        authors = []

        for line in lines:
            if len(line) < 6:
                continue
            tag = line[:2].strip()
            value = line[6:].strip()

            if tag in ris_to_standard:
                field = ris_to_standard[tag]
                if field == "authors":
                    authors.append(value)
                else:
                    record[field] = value

        if authors:
            record["authors"] = "; ".join(authors)

        return record

    def _import_json(self, filepath: Path) -> List[Dict[str, Any]]:
        """Import from JSON file."""
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)

            if isinstance(data, list):
                records = data
            elif isinstance(data, dict):
                # Try common keys
                for key in ["items", "results", "data", "records"]:
                    if key in data:
                        records = data[key]
                        break
                else:
                    records = [data]
            else:
                records = []

            for record in records:
                record["source_database"] = "Local_Import"
                record["retrieved_at"] = timestamp()

            self.logger.info(f"Imported {len(records)} records from JSON")
            return records
        except Exception as e:
            self.logger.error(f"JSON import error: {e}")
            return []

    def _map_columns_to_standard(self, row: Dict[str, Any]) -> Dict[str, Any]:
        """Map arbitrary column names to standard fields."""
        # Column name aliases
        aliases = {
            "title": ["title", "Title", "TI", "TITLE", "论文标题", "题名"],
            "authors": [
                "authors", "Authors", "author", "AU", "AUTHORS",
                "作者", "author_list", "creator",
            ],
            "year": [
                "year", "Year", "YEAR", "PY", "publication_year",
                "pub_year", "出版年", "年份",
            ],
            "journal": [
                "journal", "Journal", "JOURNAL", "JO", "JA",
                "journal_name", "source", "publication", "期刊", "来源",
            ],
            "abstract": [
                "abstract", "Abstract", "AB", "ABSTRACT",
                "摘要", "abstract_text", "description",
            ],
            "keywords": [
                "keywords", "Keywords", "KW", "KEYWORDS",
                "keyword", "关键词", "subject", "topics",
            ],
            "doi": ["doi", "DOI", "DO", "doi_number"],
            "url": ["url", "URL", "UR", "link", "url_link"],
            "citation_count": [
                "citation_count", "citations", "cited_by",
                "cited_by_count", "引用次数",
            ],
            "document_type": [
                "document_type", "type", "DT", "文献类型",
                "publication_type",
            ],
            "language": ["language", "Language", "LA", "语言"],
        }

        mapped = {}
        for std_field, aliases_list in aliases.items():
            for alias in aliases_list:
                if alias in row:
                    mapped[std_field] = row[alias]
                    break

        # Copy unmapped fields too
        for k, v in row.items():
            if k not in mapped:
                mapped[k] = v

        return mapped

    # ------------------------------------------------------------------
    # Fetch from all configured sources
    # ------------------------------------------------------------------

    def fetch_all(
        self,
        queries: Dict[str, str],
        databases: List[str],
        project_dir: Path,
        max_results: int = None,
    ) -> Dict[str, List[Dict[str, Any]]]:
        """Fetch metadata from all configured databases.

        Args:
            queries: Dict mapping database name -> query string
            databases: List of database names to query
            project_dir: Project directory for saving output
            max_results: Max results per database

        Returns:
            Dict mapping database name -> list of records
        """
        all_results = {}

        fetch_map = {
            "OpenAlex": ("openalex", self.fetch_openalex),
            "Crossref": ("crossref", self.fetch_crossref),
            "Semantic Scholar": (
                "semantic_scholar",
                self.fetch_semantic_scholar,
            ),
            "Semantic_Scholar": (
                "semantic_scholar",
                self.fetch_semantic_scholar,
            ),
        }

        for db_name in databases:
            if db_name == "Unpaywall":
                continue  # Unpaywall used for OA enrichment, not fetching

            if db_name == "Local_Import":
                continue  # Handled separately

            if db_name in fetch_map:
                key, fetch_func = fetch_map[db_name]
                query = queries.get(db_name, queries.get(key, ""))

                if not query:
                    self.logger.warning(f"No query for {db_name}, skipping")
                    continue

                try:
                    results = fetch_func(
                        query, max_results=max_results, project_dir=project_dir
                    )
                    all_results[key] = results
                except Exception as e:
                    self.logger.error(f"Failed to fetch from {db_name}: {e}")
                    all_results[key] = []
            else:
                self.logger.info(
                    f"{db_name} requires manual import or is disabled"
                )
                all_results[db_name.lower()] = []

        # Save consolidated raw metadata
        all_items = []
        for source, records in all_results.items():
            all_items.extend(records)

        if all_items:
            consolidated_path = (
                project_dir / "02_metadata_raw" / "all_raw_consolidated.json"
            )
            save_json(all_items, consolidated_path, self.logger)

        return all_results

    # ------------------------------------------------------------------
    # Sample data (for demo/testing)
    # ------------------------------------------------------------------

    def generate_sample_data(self) -> List[Dict[str, Any]]:
        """Generate sample literature records for demo purposes.

        THESE ARE SAMPLE DATA - NOT REAL LITERATURE.
        DOIs point to real journals but are illustrative only.
        Not for use in actual research.

        Returns:
            List of sample standardized metadata dicts
        """
        samples = [
            {
                "title": "Generative AI in Design Education: A Scoping Review of Current Practices",
                "authors": "Smith, J.; Chen, L.; Williams, R.",
                "year": 2024,
                "journal": "Design Studies",
                "abstract": "This scoping review examines the integration of generative AI tools in design education contexts, analyzing 85 empirical studies published between 2020-2024. We identify four main thematic areas: AI-assisted ideation, automated design critique, personalized learning environments, and ethical considerations in AI-augmented design pedagogy.",
                "keywords": "generative AI; design education; scoping review; AI-assisted design; design pedagogy",
                "doi": "10.1016/j.destud.2024.sample01",
                "url": "https://doi.org/10.1016/j.destud.2024.sample01",
                "source_database": "SAMPLE_DATA",
                "citation_count": 42,
                "open_access_status": "open",
                "pdf_url": "",
                "document_type": "journal-article",
                "language": "en",
                "retrieved_at": timestamp(),
            },
            {
                "title": "Text-to-Image AI in Industrial Design Education: Student Perceptions and Learning Outcomes",
                "authors": "Park, S.; Mueller, A.; Kim, H.",
                "year": 2023,
                "journal": "International Journal of Technology and Design Education",
                "abstract": "This study investigates how industrial design students utilize text-to-image generative AI tools (Stable Diffusion, Midjourney, DALL-E) during concept development phases. Using a mixed-methods approach with 120 undergraduate students, we find that AI tools significantly accelerate ideation but require critical visual literacy skills.",
                "keywords": "text-to-image AI; industrial design; design education; visual literacy; concept development",
                "doi": "10.1007/s10798-023-sample02",
                "url": "https://doi.org/10.1007/s10798-023-sample02",
                "source_database": "SAMPLE_DATA",
                "citation_count": 28,
                "open_access_status": "open",
                "pdf_url": "",
                "document_type": "journal-article",
                "language": "en",
                "retrieved_at": timestamp(),
            },
            {
                "title": "Large Language Models as Design Critique Partners: An Empirical Study",
                "authors": "Garcia, M.; Thompson, D.; Lee, J.",
                "year": 2024,
                "journal": "Computers in Human Behavior",
                "abstract": "This research explores the use of large language models (LLMs) as automated design critique generators in undergraduate design education. Through a controlled experiment with 80 participants, we compare human and AI-generated design feedback across multiple dimensions including accuracy, specificity, and pedagogical value.",
                "keywords": "large language models; design critique; design education; AI feedback; human-AI collaboration",
                "doi": "10.1016/j.chb.2024.sample03",
                "url": "https://doi.org/10.1016/j.chb.2024.sample03",
                "source_database": "SAMPLE_DATA",
                "citation_count": 15,
                "open_access_status": "closed",
                "pdf_url": "",
                "document_type": "journal-article",
                "language": "en",
                "retrieved_at": timestamp(),
            },
            {
                "title": "Creativity in the Age of AI: How Generative Models Reshape Design Thinking",
                "authors": "Nakamura, Y.; Brown, K.; Ahmed, F.",
                "year": 2023,
                "journal": "Creativity Research Journal",
                "abstract": "This theoretical paper examines the philosophical and practical implications of generative AI for creative processes in design. We propose a framework for understanding human-AI co-creativity in design contexts, drawing on cognitive science, design theory, and empirical studies of AI tool usage.",
                "keywords": "creativity; generative AI; design thinking; co-creativity; human-AI interaction",
                "doi": "10.1080/10400419.2023.sample04",
                "url": "https://doi.org/10.1080/10400419.2023.sample04",
                "source_database": "SAMPLE_DATA",
                "citation_count": 55,
                "open_access_status": "open",
                "pdf_url": "",
                "document_type": "journal-article",
                "language": "en",
                "retrieved_at": timestamp(),
            },
            {
                "title": "Ethical Challenges of Generative AI in Design Pedagogy: A Systematic Review",
                "authors": "O'Brien, C.; Zhang, W.; Davis, R.",
                "year": 2024,
                "journal": "International Journal of Design",
                "abstract": "This systematic review identifies and categorizes ethical challenges arising from generative AI adoption in design pedagogy. Analyzing 60 publications, we identify concerns around intellectual property, algorithmic bias, skill atrophy, assessment integrity, and the digital divide.",
                "keywords": "ethics; generative AI; design pedagogy; systematic review; academic integrity",
                "doi": "10.57698/ijdesign.2024.sample05",
                "url": "https://doi.org/10.57698/ijdesign.2024.sample05",
                "source_database": "SAMPLE_DATA",
                "citation_count": 33,
                "open_access_status": "open",
                "pdf_url": "",
                "document_type": "journal-article",
                "language": "en",
                "retrieved_at": timestamp(),
            },
            {
                "title": "Diffusion Models in Product Design Workflow: Opportunities and Challenges",
                "authors": "Andersson, L.; Patel, N.",
                "year": 2023,
                "journal": "Design Science",
                "abstract": "This paper presents a comprehensive analysis of how diffusion models (DALL-E 2, Stable Diffusion, Midjourney) are being integrated into professional and educational product design workflows. We identify key opportunities for creative exploration alongside significant challenges in design control and iteration.",
                "keywords": "diffusion models; product design; design workflow; AI-assisted design; creative control",
                "doi": "10.1017/dsj.2023.sample06",
                "url": "https://doi.org/10.1017/dsj.2023.sample06",
                "source_database": "SAMPLE_DATA",
                "citation_count": 19,
                "open_access_status": "open",
                "pdf_url": "",
                "document_type": "journal-article",
                "language": "en",
                "retrieved_at": timestamp(),
            },
            {
                "title": "AI Literacy in Design Education: Preparing Students for AI-Augmented Practice",
                "authors": "Wong, E.; Martinez, C.; Singh, R.",
                "year": 2024,
                "journal": "She Ji: The Journal of Design, Economics, and Innovation",
                "abstract": "This study proposes an AI literacy framework specifically tailored for design education. Based on a Delphi study with 30 design educators and AI experts, we identify six core competencies: AI tool proficiency, prompt engineering, critical evaluation, ethical reasoning, creative integration, and meta-cognitive awareness.",
                "keywords": "AI literacy; design education; competency framework; Delphi study; prompt engineering",
                "doi": "10.1016/j.sheji.2024.sample07",
                "url": "https://doi.org/10.1016/j.sheji.2024.sample07",
                "source_database": "SAMPLE_DATA",
                "citation_count": 8,
                "open_access_status": "open",
                "pdf_url": "",
                "document_type": "journal-article",
                "language": "en",
                "retrieved_at": timestamp(),
            },
            {
                "title": "Comparing Human and AI-Generated Design Concepts: A Blind Evaluation Study",
                "authors": "Torres, F.; Johansson, M.; Yamamoto, K.",
                "year": 2023,
                "journal": "Design Issues",
                "abstract": "In this blind evaluation study, 45 professional designers and 120 design students evaluated design concepts generated by humans and by AI systems. Results indicate that while AI-generated concepts score higher on novelty, human-generated concepts are rated higher on feasibility and contextual appropriateness.",
                "keywords": "design evaluation; AI-generated design; human-AI comparison; novelty; feasibility",
                "doi": "10.1162/desi.2023.sample08",
                "url": "https://doi.org/10.1162/desi.2023.sample08",
                "source_database": "SAMPLE_DATA",
                "citation_count": 25,
                "open_access_status": "closed",
                "pdf_url": "",
                "document_type": "journal-article",
                "language": "en",
                "retrieved_at": timestamp(),
            },
            {
                "title": "Generative Adversarial Networks for Design Form Exploration in Education",
                "authors": "Henderson, P.; Liu, X.",
                "year": 2022,
                "journal": "Research in Engineering Design",
                "abstract": "This study explores how GANs can be integrated into engineering design education for form exploration and optimization. Using a case study approach with 45 mechanical engineering design students, we demonstrate learning gains in parametric thinking and generative design literacy.",
                "keywords": "GANs; design form exploration; engineering design education; parametric thinking; generative design",
                "doi": "10.1007/s00163-022-sample09",
                "url": "https://doi.org/10.1007/s00163-022-sample09",
                "source_database": "SAMPLE_DATA",
                "citation_count": 12,
                "open_access_status": "open",
                "pdf_url": "",
                "document_type": "journal-article",
                "language": "en",
                "retrieved_at": timestamp(),
            },
            {
                "title": "The Impact of AI Image Generators on Student Design Process: A Longitudinal Study",
                "authors": "Fischer, A.; Demir, B.; Roberts, C.",
                "year": 2024,
                "journal": "Thinking Skills and Creativity",
                "abstract": "This longitudinal study tracks 60 design students over two semesters to examine how access to AI image generators affects their design process, creative confidence, and design outcomes. We find an initial boost in ideation quantity followed by a period of creative adaptation and strategy refinement.",
                "keywords": "AI image generators; design process; longitudinal study; creative confidence; design education",
                "doi": "10.1016/j.tsc.2024.sample10",
                "url": "https://doi.org/10.1016/j.tsc.2024.sample10",
                "source_database": "SAMPLE_DATA",
                "citation_count": 6,
                "open_access_status": "open",
                "pdf_url": "",
                "document_type": "journal-article",
                "language": "en",
                "retrieved_at": timestamp(),
            },
            {
                "title": "Prompt Engineering as Design Skill: Pedagogical Approaches in Creative Technology Education",
                "authors": "Bergman, T.; Okonkwo, C.; Lee, S.",
                "year": 2024,
                "journal": "CoDesign",
                "abstract": "This paper reconceptualizes prompt engineering as a core design skill rather than a technical task. Through action research in two graduate-level design programs, we develop pedagogical approaches for teaching prompt design as iterative, reflective, and collaborative practice.",
                "keywords": "prompt engineering; design skill; creative technology; pedagogy; action research",
                "doi": "10.1080/15710882.2024.sample11",
                "url": "https://doi.org/10.1080/15710882.2024.sample11",
                "source_database": "SAMPLE_DATA",
                "citation_count": 3,
                "open_access_status": "closed",
                "pdf_url": "",
                "document_type": "journal-article",
                "language": "en",
                "retrieved_at": timestamp(),
            },
            {
                "title": "A Bibliometric Analysis of AI in Design Research: 2015-2024",
                "authors": "Kowalski, J.; Ng, W.; Peterson, M.",
                "year": 2024,
                "journal": "Design Science",
                "abstract": "This bibliometric analysis maps the landscape of AI-related design research publications over the past decade. Using data from Scopus and WoS, we identify research fronts, collaboration networks, and emerging topics at the intersection of artificial intelligence and design.",
                "keywords": "bibliometric analysis; AI; design research; research trends; co-citation analysis",
                "doi": "10.1017/dsj.2024.sample12",
                "url": "https://doi.org/10.1017/dsj.2024.sample12",
                "source_database": "SAMPLE_DATA",
                "citation_count": 10,
                "open_access_status": "open",
                "pdf_url": "",
                "document_type": "journal-article",
                "language": "en",
                "retrieved_at": timestamp(),
            },
        ]

        self.logger.warning(
            f"Generated {len(samples)} SAMPLE records - DO NOT USE FOR REAL RESEARCH"
        )
        return samples
