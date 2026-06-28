"""
Deduplication and cleaning module for Design Review Workflow.
v0.3.2: Conservative 5-level dedup with potential-duplicate tracking.
"""

import difflib
import logging
import re
import uuid
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

try:
    import pandas as pd
except ImportError:
    pd = None

from .utils import normalize_doi, normalize_title, normalize_title_for_matching, normalize_author_name


class Deduplicator:
    """Deduplicates and cleans imported literature metadata.

    v0.3.2: Conservative 5-level strategy with potential-duplicate tracking:
    1. Normalized DOI exact match → confirmed duplicate
    2. Normalized title exact match → confirmed duplicate
    3. Title similarity >= 0.94 + same year → confirmed duplicate
    4. Title similarity >= 0.90 + same first author + year within ±1 → confirmed duplicate
    5. DOI missing + title similarity >= 0.88 + same journal + year → confirmed duplicate

    Matches below these thresholds are flagged as `potential_duplicate`,
    NOT auto-merged. They go to manual_review for researcher judgment.
    """

    # v0.3.2 conservative thresholds
    CONFIRMED_THRESHOLD_L3 = 0.94   # title similarity + same year
    CONFIRMED_THRESHOLD_L4 = 0.90   # title similarity + same first author + year ±1
    CONFIRMED_THRESHOLD_L5 = 0.88   # DOI missing + title similarity + same journal + year

    # Thresholds for flagging potential duplicates (below confirmed, above this = flag)
    POTENTIAL_THRESHOLD_TITLE_YEAR = 0.80     # title + year
    POTENTIAL_THRESHOLD_TITLE_AUTHOR = 0.75   # title + author
    POTENTIAL_THRESHOLD_TITLE_JOURNAL = 0.75  # title + journal

    def __init__(self):
        self.logger = logging.getLogger("DesignReview.Deduplicator")
        self.stats: Dict[str, Any] = {}
        self.source_overlap: Dict[str, Dict[str, int]] = {}
        self.potential_duplicates: List[Dict[str, Any]] = []

    def deduplicate(
        self, records: List[Dict[str, Any]]
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], Dict[str, Any]]:
        """Deduplicate a list of metadata records using conservative 5-level strategy.

        Returns:
            Tuple of (unique_records, confirmed_duplicates, report)
        """
        self.logger.info(
            f"Deduplicating {len(records)} records "
            f"(v0.3.2 conservative thresholds: L3>={self.CONFIRMED_THRESHOLD_L3}, "
            f"L4>={self.CONFIRMED_THRESHOLD_L4}, L5>={self.CONFIRMED_THRESHOLD_L5})..."
        )
        self.potential_duplicates = []

        # Initialize tracking fields
        for r in records:
            r["duplicate_group_id"] = ""
            r["primary_record_id"] = ""
            r["dedup_level"] = 0
            r["dedup_reason"] = ""
            r["source_databases_merged"] = ""
            r["fields_merged"] = ""
            r["potential_duplicate_group_id"] = ""
            r["potential_duplicate_of"] = ""

        # Assign stable IDs
        for i, r in enumerate(records):
            r["_record_id"] = str(uuid.uuid4())[:8]

        seen_dois: Dict[str, str] = {}
        seen_titles: Dict[str, str] = {}

        stats = {
            "total_input": len(records),
            "level_1_doi_duplicates": 0,
            "level_2_title_duplicates": 0,
            "level_3_title_similarity_year_duplicates": 0,
            "level_4_title_author_year_duplicates": 0,
            "level_5_doi_missing_title_journal_year_duplicates": 0,
            "potential_duplicates_flagged": 0,
            "total_confirmed_duplicates": 0,
            "total_potential_duplicates": 0,
            "unique_output": 0,
        }

        duplicate_ids: Set[str] = set()
        dup_to_primary: Dict[str, str] = {}
        dup_to_level: Dict[str, int] = {}
        dup_to_reason: Dict[str, str] = {}

        # Potential duplicate tracking (NOT auto-merged)
        potential_pairs: List[Dict[str, Any]] = []
        potential_group_counter = 0
        flagged_pairs: Set[Tuple[str, str]] = set()  # track pairs to avoid double-flagging

        # ================================================================
        # Level 1: Normalized DOI exact match → confirmed duplicate
        # ================================================================
        for r in records:
            doi = normalize_doi(r.get("doi", "") or "")
            if doi:
                if doi in seen_dois:
                    primary_id = seen_dois[doi]
                    duplicate_ids.add(r["_record_id"])
                    dup_to_primary[r["_record_id"]] = primary_id
                    dup_to_level[r["_record_id"]] = 1
                    dup_to_reason[r["_record_id"]] = (
                        f"L1-DOI exact match: '{doi}'"
                    )
                    stats["level_1_doi_duplicates"] += 1
                else:
                    seen_dois[doi] = r["_record_id"]

        # ================================================================
        # Level 2: Normalized title exact match → confirmed duplicate
        # ================================================================
        for r in records:
            if r["_record_id"] in duplicate_ids:
                continue
            title = normalize_title_for_matching(r.get("title", "") or "")
            if title and len(title) > 10:
                if title in seen_titles:
                    primary_id = seen_titles[title]
                    duplicate_ids.add(r["_record_id"])
                    dup_to_primary[r["_record_id"]] = primary_id
                    dup_to_level[r["_record_id"]] = 2
                    dup_to_reason[r["_record_id"]] = (
                        f"L2-Title exact match: '{title[:80]}'"
                    )
                    stats["level_2_title_duplicates"] += 1
                else:
                    seen_titles[title] = r["_record_id"]

        # ================================================================
        # Level 3: Title similarity >= 0.94 + same year → confirmed duplicate
        # ================================================================
        candidates_l3 = [
            (r["_record_id"], normalize_title_for_matching(r.get("title", "") or ""),
             str(r.get("year", "") or ""))
            for r in records if r["_record_id"] not in duplicate_ids
        ]
        seen_l3: Set[str] = set()
        for i in range(len(candidates_l3)):
            rid_a, title_a, year_a = candidates_l3[i]
            if rid_a in seen_l3:
                continue
            if not title_a or not year_a or len(title_a) < 15:
                continue
            for j in range(i + 1, len(candidates_l3)):
                rid_b, title_b, year_b = candidates_l3[j]
                if rid_b in seen_l3:
                    continue
                if not title_b or not year_b or len(title_b) < 15:
                    continue
                if year_a != year_b:
                    continue
                ratio = difflib.SequenceMatcher(None, title_a, title_b).ratio()
                if ratio >= self.CONFIRMED_THRESHOLD_L3:
                    duplicate_ids.add(rid_b)
                    dup_to_primary[rid_b] = rid_a
                    dup_to_level[rid_b] = 3
                    dup_to_reason[rid_b] = (
                        f"L3-Title similarity {ratio:.3f}>={self.CONFIRMED_THRESHOLD_L3} "
                        f"+ same year {year_a}: '{title_a[:50]}...' ~ '{title_b[:50]}...'"
                    )
                    stats["level_3_title_similarity_year_duplicates"] += 1
                    seen_l3.add(rid_b)
                elif ratio >= self.POTENTIAL_THRESHOLD_TITLE_YEAR:
                    pair_key = (min(rid_a, rid_b), max(rid_a, rid_b))
                    if pair_key in flagged_pairs:
                        continue
                    flagged_pairs.add(pair_key)
                    # Flag as potential duplicate, do NOT merge
                    potential_group_counter += 1
                    gid = f"POTENTIAL_{potential_group_counter:04d}"
                    potential_pairs.append({
                        "record_a_id": rid_a,
                        "record_b_id": rid_b,
                        "title_a": title_a[:100],
                        "title_b": title_b[:100],
                        "similarity": round(ratio, 3),
                        "match_type": "title_year_similarity",
                        "potential_group_id": gid,
                        "reason": (
                            f"Title similarity {ratio:.3f} (below L3 threshold "
                            f"{self.CONFIRMED_THRESHOLD_L3}) + same year {year_a}"
                        ),
                    })
                    stats["potential_duplicates_flagged"] += 1

        # ================================================================
        # Level 4: Title similarity >= 0.90 + same first author + year ±1
        # ================================================================
        candidates_l4 = [
            r for r in records if r["_record_id"] not in duplicate_ids
        ]
        seen_l4: Set[str] = set()
        for i in range(len(candidates_l4)):
            ra = candidates_l4[i]
            if ra["_record_id"] in seen_l4:
                continue
            title_a = normalize_title_for_matching(ra.get("title", "") or "")
            auth_a = normalize_author_name(
                (ra.get("authors", "") or "").split(";")[0] if ra.get("authors") else ""
            )
            year_a_val = ra.get("year")
            try:
                year_a_int = int(year_a_val) if year_a_val is not None else None
            except (ValueError, TypeError):
                year_a_int = None
            if not title_a or not auth_a or year_a_int is None or len(title_a) < 15:
                continue

            for j in range(i + 1, len(candidates_l4)):
                rb = candidates_l4[j]
                if rb["_record_id"] in seen_l4:
                    continue
                title_b = normalize_title_for_matching(rb.get("title", "") or "")
                auth_b = normalize_author_name(
                    (rb.get("authors", "") or "").split(";")[0] if rb.get("authors") else ""
                )
                year_b_val = rb.get("year")
                try:
                    year_b_int = int(year_b_val) if year_b_val is not None else None
                except (ValueError, TypeError):
                    year_b_int = None
                if not title_b or not auth_b or year_b_int is None or len(title_b) < 15:
                    continue
                if auth_a != auth_b:
                    continue
                if abs(year_a_int - year_b_int) > 1:
                    continue

                ratio = difflib.SequenceMatcher(None, title_a, title_b).ratio()
                if ratio >= self.CONFIRMED_THRESHOLD_L4:
                    duplicate_ids.add(rb["_record_id"])
                    dup_to_primary[rb["_record_id"]] = ra["_record_id"]
                    dup_to_level[rb["_record_id"]] = 4
                    dup_to_reason[rb["_record_id"]] = (
                        f"L4-Title similarity {ratio:.3f}>={self.CONFIRMED_THRESHOLD_L4} "
                        f"+ same first author '{auth_a}' + year {year_a_int}/{year_b_int}: "
                        f"'{title_a[:40]}...' ~ '{title_b[:40]}...'"
                    )
                    stats["level_4_title_author_year_duplicates"] += 1
                    seen_l4.add(rb["_record_id"])
                elif ratio >= self.POTENTIAL_THRESHOLD_TITLE_AUTHOR:
                    pair_key = (min(ra["_record_id"], rb["_record_id"]),
                                max(ra["_record_id"], rb["_record_id"]))
                    if pair_key in flagged_pairs:
                        continue
                    flagged_pairs.add(pair_key)
                    potential_group_counter += 1
                    gid = f"POTENTIAL_{potential_group_counter:04d}"
                    potential_pairs.append({
                        "record_a_id": ra["_record_id"],
                        "record_b_id": rb["_record_id"],
                        "title_a": title_a[:100],
                        "title_b": title_b[:100],
                        "similarity": round(ratio, 3),
                        "match_type": "title_author_year_similarity",
                        "potential_group_id": gid,
                        "reason": (
                            f"Title similarity {ratio:.3f} (below L4 threshold "
                            f"{self.CONFIRMED_THRESHOLD_L4}) + same author '{auth_a}' "
                            f"+ year {year_a_int}/{year_b_int}"
                        ),
                    })
                    stats["potential_duplicates_flagged"] += 1

        # ================================================================
        # Level 5: DOI missing + title similarity >= 0.88 + same journal + year
        # ================================================================
        candidates_l5 = [
            r for r in records if r["_record_id"] not in duplicate_ids
        ]
        seen_l5_dedup: Set[str] = set()
        for i in range(len(candidates_l5)):
            ra = candidates_l5[i]
            if ra["_record_id"] in seen_l5_dedup:
                continue
            # Both must be missing DOI for L5
            doi_a = normalize_doi(ra.get("doi", "") or "")
            if doi_a:
                continue
            title_a = normalize_title_for_matching(ra.get("title", "") or "")
            journal_a = (ra.get("journal", "") or "").lower().strip()
            year_a_str = str(ra.get("year", "") or "")
            if not title_a or not journal_a or not year_a_str or len(title_a) < 15:
                continue

            for j in range(i + 1, len(candidates_l5)):
                rb = candidates_l5[j]
                if rb["_record_id"] in seen_l5_dedup:
                    continue
                doi_b = normalize_doi(rb.get("doi", "") or "")
                if doi_b:
                    continue
                title_b = normalize_title_for_matching(rb.get("title", "") or "")
                journal_b = (rb.get("journal", "") or "").lower().strip()
                year_b_str = str(rb.get("year", "") or "")
                if not title_b or not journal_b or not year_b_str or len(title_b) < 15:
                    continue
                if year_a_str != year_b_str:
                    continue

                # Journal must be similar
                j_ratio = difflib.SequenceMatcher(None, journal_a, journal_b).ratio()
                if j_ratio < 0.80:
                    continue

                t_ratio = difflib.SequenceMatcher(None, title_a, title_b).ratio()
                if t_ratio >= self.CONFIRMED_THRESHOLD_L5:
                    duplicate_ids.add(rb["_record_id"])
                    dup_to_primary[rb["_record_id"]] = ra["_record_id"]
                    dup_to_level[rb["_record_id"]] = 5
                    dup_to_reason[rb["_record_id"]] = (
                        f"L5-DOI missing + title similarity {t_ratio:.3f}>="
                        f"{self.CONFIRMED_THRESHOLD_L5} + journal '{journal_a[:30]}' "
                        f"(j_sim={j_ratio:.2f}) + year {year_a_str}"
                    )
                    stats["level_5_doi_missing_title_journal_year_duplicates"] += 1
                    seen_l5_dedup.add(rb["_record_id"])
                elif t_ratio >= self.POTENTIAL_THRESHOLD_TITLE_JOURNAL:
                    pair_key = (min(ra["_record_id"], rb["_record_id"]),
                                max(ra["_record_id"], rb["_record_id"]))
                    if pair_key in flagged_pairs:
                        continue
                    flagged_pairs.add(pair_key)
                    potential_group_counter += 1
                    gid = f"POTENTIAL_{potential_group_counter:04d}"
                    potential_pairs.append({
                        "record_a_id": ra["_record_id"],
                        "record_b_id": rb["_record_id"],
                        "title_a": title_a[:100],
                        "title_b": title_b[:100],
                        "similarity": round(t_ratio, 3),
                        "match_type": "title_journal_year_similarity",
                        "potential_group_id": gid,
                        "reason": (
                            f"DOI missing + title similarity {t_ratio:.3f} (below L5 "
                            f"threshold {self.CONFIRMED_THRESHOLD_L5}) + journal "
                            f"'{journal_a[:30]}' (j_sim={j_ratio:.2f}) + year {year_a_str}"
                        ),
                    })
                    stats["potential_duplicates_flagged"] += 1

        # ================================================================
        # Build duplicate groups and merge fields (confirmed duplicates only)
        # ================================================================
        def resolve_primary(rid: str) -> str:
            visited = set()
            current = rid
            while current in dup_to_primary:
                if current in visited:
                    break
                visited.add(current)
                current = dup_to_primary[current]
            return current

        # Collect all primary IDs (records that have duplicates pointing to them)
        all_primary_ids: Set[str] = set()
        for rid in duplicate_ids:
            all_primary_ids.add(resolve_primary(rid))

        primary_to_group: Dict[str, str] = {}
        for primary_id in all_primary_ids:
            primary_to_group[primary_id] = str(uuid.uuid4())[:8]

        # Tag all records
        for r in records:
            if r["_record_id"] in duplicate_ids:
                primary = resolve_primary(r["_record_id"])
                r["primary_record_id"] = primary
                r["duplicate_group_id"] = primary_to_group.get(primary, "")
                r["dedup_level"] = dup_to_level.get(r["_record_id"], 0)
                r["dedup_reason"] = dup_to_reason.get(r["_record_id"], "")
            elif r["_record_id"] in all_primary_ids:
                # Primary record — use the same group as its duplicates
                r["duplicate_group_id"] = primary_to_group.get(r["_record_id"], str(uuid.uuid4())[:8])
                r["primary_record_id"] = r["_record_id"]
            else:
                # Truly unique record (no duplicates at all)
                r["duplicate_group_id"] = str(uuid.uuid4())[:8]
                r["primary_record_id"] = r["_record_id"]

        # Tag potential duplicates on records
        for pp in potential_pairs:
            for r in records:
                if r["_record_id"] == pp["record_a_id"]:
                    r["potential_duplicate_group_id"] = pp["potential_group_id"]
                    r["potential_duplicate_of"] = pp["record_b_id"]
                elif r["_record_id"] == pp["record_b_id"]:
                    r["potential_duplicate_group_id"] = pp["potential_group_id"]
                    r["potential_duplicate_of"] = pp["record_a_id"]

        # Merge fields from confirmed duplicates into primary
        groups: Dict[str, List[Dict]] = defaultdict(list)
        for r in records:
            gid = r.get("duplicate_group_id", "")
            if gid:
                groups[gid].append(r)

        for gid, group_records in groups.items():
            primary_rec = next(
                (r for r in group_records if r["_record_id"] not in duplicate_ids),
                group_records[0]
            )
            all_sources = sorted(set(
                r.get("source_database", "") for r in group_records
                if r.get("source_database", "")
            ))
            for r in group_records:
                r["source_databases_merged"] = "; ".join(all_sources)

            if len(group_records) > 1:
                merged_fields = []
                dup_records = [r for r in group_records if r["_record_id"] in duplicate_ids]
                for dup in dup_records:
                    for field in ["abstract", "keywords", "citation_count", "doi", "url",
                                  "open_access_status", "pdf_url"]:
                        if not primary_rec.get(field) and dup.get(field):
                            primary_rec[field] = dup[field]
                            merged_fields.append(field)
                primary_rec["fields_merged"] = "; ".join(sorted(set(merged_fields)))

        # Build potential duplicate pairs as records for export
        self.potential_duplicates = potential_pairs

        # Split into unique and duplicate
        unique = [r for r in records if r["_record_id"] not in duplicate_ids]
        duplicates = [r for r in records if r["_record_id"] in duplicate_ids]

        stats["total_confirmed_duplicates"] = len(duplicates)
        stats["total_potential_duplicates"] = len(potential_pairs)
        stats["unique_output"] = len(unique)
        stats["dedup_rate"] = (
            f"{stats['total_confirmed_duplicates'] / max(stats['total_input'], 1) * 100:.1f}%"
        )

        # Cross-source overlap
        self._analyze_source_overlap(records, duplicate_ids, primary_to_group)

        self.logger.info(
            f"Deduplication complete: {stats['unique_output']} unique, "
            f"{stats['total_confirmed_duplicates']} confirmed duplicates "
            f"({stats['dedup_rate']}), "
            f"{stats['total_potential_duplicates']} potential duplicates flagged"
        )
        self.logger.info(
            f"  L1(DOI): {stats['level_1_doi_duplicates']}, "
            f"L2(Title): {stats['level_2_title_duplicates']}, "
            f"L3(Title>=.94+Yr): {stats['level_3_title_similarity_year_duplicates']}, "
            f"L4(Title>=.90+Auth+Yr±1): {stats['level_4_title_author_year_duplicates']}, "
            f"L5(NoDOI+Title>=.88+Jrnl+Yr): {stats['level_5_doi_missing_title_journal_year_duplicates']}"
        )

        # Clean up internal tracking fields
        for r in records:
            r.pop("_record_id", None)
            r.pop("_index", None)

        self.stats = stats
        report = self._generate_report(stats)
        return unique, duplicates, report

    def _analyze_source_overlap(
        self,
        records: List[Dict[str, Any]],
        duplicate_ids: Set[str],
        primary_to_group: Dict[str, str],
    ):
        """Analyze cross-source overlap patterns."""
        sources = sorted(set(
            r.get("source_database", "Unknown") for r in records
        ))
        self.source_overlap = {}

        source_counts: Dict[str, int] = defaultdict(int)
        for r in records:
            src = r.get("source_database", "Unknown")
            source_counts[src] += 1

        groups: Dict[str, List[Dict]] = defaultdict(list)
        for r in records:
            groups[r.get("duplicate_group_id", "")].append(r)

        multi_source_groups = 0
        cross_source_pairs: Dict[Tuple[str, str], int] = defaultdict(int)

        for gid, group_records in groups.items():
            if not gid:
                continue
            group_sources = set(
                r.get("source_database", "") for r in group_records
            )
            if len(group_sources) > 1:
                multi_source_groups += 1
                src_list = sorted(group_sources)
                for i in range(len(src_list)):
                    for j in range(i + 1, len(src_list)):
                        cross_source_pairs[(src_list[i], src_list[j])] += 1

        # Also count potential duplicate cross-source pairs
        for pp in self.potential_duplicates:
            src_a = ""
            src_b = ""
            for r in records:
                if r.get("_record_id") == pp.get("record_a_id"):
                    src_a = r.get("source_database", "")
                if r.get("_record_id") == pp.get("record_b_id"):
                    src_b = r.get("source_database", "")
            if src_a and src_b and src_a != src_b:
                key = tuple(sorted([src_a, src_b]))
                cross_source_pairs[key] += 1

        self.source_overlap = {
            "source_counts": dict(source_counts),
            "multi_source_groups": multi_source_groups,
            "total_groups": len(groups),
            "potential_cross_source_pairs": len([
                pp for pp in self.potential_duplicates
            ]),
            "cross_source_pairs": {
                f"{a} <-> {b}": count
                for (a, b), count in sorted(cross_source_pairs.items())
            },
            "overlap_rate": (
                f"{multi_source_groups / max(len(groups), 1) * 100:.1f}%"
            ),
        }

        self.logger.info(
            f"Cross-source overlap: {multi_source_groups}/{len(groups)} confirmed groups "
            f"({self.source_overlap['overlap_rate']}) span multiple sources"
        )

    def merge_source_records(
        self, source_results: Dict[str, List[Dict[str, Any]]]
    ) -> List[Dict[str, Any]]:
        """Merge records from multiple sources, tracking provenance."""
        all_records = []
        for source, records in source_results.items():
            for record in records:
                if "source_database" not in record:
                    record["source_database"] = source
                all_records.append(record)
        self.logger.info(
            f"Merged {len(all_records)} records from {len(source_results)} sources"
        )
        return all_records

    def clean_records(
        self, records: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Clean and normalize metadata records."""
        self.logger.info(f"Cleaning {len(records)} records...")

        cleaned = []
        removed_empty_title = 0
        removed_invalid_year = 0

        for record in records:
            title = (record.get("title") or "").strip()
            if not title:
                removed_empty_title += 1
                continue

            year = record.get("year")
            try:
                year = int(year) if year is not None else None
                if year and (year < 1900 or year > 2030):
                    removed_invalid_year += 1
                    year = None
            except (ValueError, TypeError):
                removed_invalid_year += 1
                year = None
            record["year"] = year

            for field in ["title", "abstract", "keywords", "journal"]:
                if field in record and record[field]:
                    record[field] = str(record[field]).strip()

            if record.get("doi"):
                record["doi"] = normalize_doi(str(record["doi"]))

            if record.get("authors"):
                authors = str(record["authors"])
                record["authors"] = re.sub(r"\s+", " ", authors.strip())

            cleaned.append(record)

        self.logger.info(
            f"Cleaning complete: {len(cleaned)} records kept, "
            f"{removed_empty_title} removed (no title), "
            f"{removed_invalid_year} removed (invalid year)"
        )
        return cleaned

    def screen_by_criteria(
        self,
        records: List[Dict[str, Any]],
        inclusion_keywords: Optional[List[str]] = None,
        exclusion_keywords: Optional[List[str]] = None,
        min_year: int = None,
        max_year: int = None,
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """Basic screening of records by keyword and year criteria."""
        included = []
        excluded = []

        for record in records:
            keep = True
            reason = ""

            year = record.get("year")
            if min_year and (year is None or year < min_year):
                keep = False
                reason = f"Before {min_year}"
            elif max_year and (year is not None and year > max_year):
                keep = False
                reason = f"After {max_year}"

            if keep and exclusion_keywords:
                text = (
                    (record.get("title") or "")
                    + " "
                    + (record.get("abstract") or "")
                ).lower()
                for kw in exclusion_keywords:
                    if kw.lower() in text:
                        keep = False
                        reason = f"Exclusion keyword: {kw}"
                        break

            if keep and inclusion_keywords:
                text = (
                    (record.get("title") or "")
                    + " "
                    + (record.get("abstract") or "")
                ).lower()
                has_any = any(kw.lower() in text for kw in inclusion_keywords)
                if not has_any:
                    keep = False
                    reason = "No inclusion keyword match"

            if keep:
                included.append(record)
            else:
                record["exclusion_reason"] = reason
                excluded.append(record)

        self.logger.info(
            f"Screening: {len(included)} included, {len(excluded)} excluded"
        )
        return included, excluded

    def _generate_report(self, stats: Dict[str, Any]) -> Dict[str, Any]:
        """Generate deduplication report."""
        return {
            "deduplication_report": {
                "timestamp": datetime.now().isoformat(),
                "version": "v0.3.2",
                "thresholds": {
                    "L3_title_similarity_same_year": self.CONFIRMED_THRESHOLD_L3,
                    "L4_title_similarity_same_author_year_pm1": self.CONFIRMED_THRESHOLD_L4,
                    "L5_doi_missing_title_similarity_same_journal_year": self.CONFIRMED_THRESHOLD_L5,
                },
                "statistics": stats,
                "methods_used": [
                    "1. Normalized DOI exact match",
                    "2. Normalized title exact match",
                    f"3. Title similarity >= {self.CONFIRMED_THRESHOLD_L3} + same year",
                    f"4. Title similarity >= {self.CONFIRMED_THRESHOLD_L4} + same first author + year ±1",
                    f"5. DOI missing + title similarity >= {self.CONFIRMED_THRESHOLD_L5} + same journal + year",
                ],
                "note": (
                    "Matches below confirmed thresholds are flagged as "
                    "potential_duplicate and put into manual_review pool. "
                    "They are NOT auto-merged."
                ),
                "cross_source_overlap": self.source_overlap,
            }
        }

    def save_results(
        self,
        project_dir: Path,
        unique_records: List[Dict[str, Any]],
        duplicate_records: List[Dict[str, Any]],
        screened_include: Optional[List[Dict[str, Any]]] = None,
        screened_exclude: Optional[List[Dict[str, Any]]] = None,
        prefix: str = "",
    ):
        """Save deduplication results including potential duplicates."""
        if pd is None:
            self.logger.error("pandas required for saving results")
            return

        clean_dir = project_dir / "03_metadata_cleaned"
        clean_dir.mkdir(parents=True, exist_ok=True)

        # Save unique records
        if unique_records:
            df_all = pd.DataFrame(unique_records)
            drop_cols = [c for c in df_all.columns if c.startswith("_")]
            if drop_cols:
                df_all = df_all.drop(columns=drop_cols, errors="ignore")
            filepath = clean_dir / f"{prefix}all_literature_cleaned.xlsx"
            df_all.to_excel(filepath, index=False)
            self.logger.info(f"Saved: {filepath}")

        # Save confirmed duplicates
        if duplicate_records:
            df_dup = pd.DataFrame(duplicate_records)
            drop_cols = [c for c in df_dup.columns if c.startswith("_")]
            if drop_cols:
                df_dup = df_dup.drop(columns=drop_cols, errors="ignore")
            filepath = clean_dir / f"{prefix}duplicate_removed.xlsx"
            df_dup.to_excel(filepath, index=False)
            self.logger.info(f"Saved: {filepath}")

            # real_duplicate_pairs.xlsx — compact pairwise view
            pairs = []
            for d in duplicate_records:
                pairs.append({
                    "Title": str(d.get("title", ""))[:80],
                    "DOI": d.get("doi", ""),
                    "Source": d.get("source_database", ""),
                    "Dedup_Level": d.get("dedup_level", ""),
                    "Dedup_Reason": str(d.get("dedup_reason", ""))[:150],
                    "Group_ID": d.get("duplicate_group_id", ""),
                    "Primary_Record_ID": d.get("primary_record_id", ""),
                    "Sources_Merged": d.get("source_databases_merged", ""),
                    "Fields_Merged": d.get("fields_merged", ""),
                })
            if pairs:
                pd.DataFrame(pairs).to_excel(
                    clean_dir / f"{prefix}duplicate_pairs.xlsx", index=False
                )

            # real_duplicate_groups.xlsx — group-level view
            groups_data = defaultdict(list)
            for d in duplicate_records:
                groups_data[d.get("duplicate_group_id", "?")].append(d)
            all_grouped = list(duplicate_records)
            # Add primary records from each group
            primary_ids = set(d.get("primary_record_id", "") for d in duplicate_records)
            for u in unique_records:
                if u.get("_record_id", u.get("primary_record_id", "")) in primary_ids:
                    all_grouped.append(u)
            if all_grouped:
                df_grp = pd.DataFrame(all_grouped)
                drop_cols = [c for c in df_grp.columns if c.startswith("_")]
                if drop_cols:
                    df_grp = df_grp.drop(columns=drop_cols, errors="ignore")
                pd.DataFrame(all_grouped).to_excel(
                    clean_dir / f"{prefix}duplicate_groups.xlsx", index=False
                )
                # Clean up - use df_grp
                df_grp.to_excel(
                    clean_dir / f"{prefix}duplicate_groups.xlsx", index=False
                )

        # Save potential duplicate pairs
        if self.potential_duplicates:
            df_pot = pd.DataFrame(self.potential_duplicates)
            filepath = clean_dir / f"{prefix}potential_duplicate_pairs.xlsx"
            df_pot.to_excel(filepath, index=False)
            self.logger.info(
                f"Saved: {filepath} ({len(self.potential_duplicates)} potential pairs)"
            )

        # Cross-source overlap XLSX
        if self.source_overlap:
            overlap_rows = []
            for pair, count in self.source_overlap.get("cross_source_pairs", {}).items():
                overlap_rows.append({"Source_Pair": pair, "Shared_Records": count})
            if overlap_rows:
                pd.DataFrame(overlap_rows).to_excel(
                    clean_dir / f"{prefix}cross_source_overlap.xlsx", index=False
                )

        # Screening results
        if screened_include is not None:
            df_inc = pd.DataFrame(screened_include)
            filepath = clean_dir / "screening_candidates.xlsx"
            df_inc.to_excel(filepath, index=False)
            self.logger.info(f"Saved: {filepath}")

        if screened_exclude is not None and screened_exclude:
            df_exc = pd.DataFrame(screened_exclude)
            filepath = clean_dir / "screening_excluded.xlsx"
            df_exc.to_excel(filepath, index=False)
            self.logger.info(f"Saved: {filepath}")

        # Markdown duplicate report
        report_path = clean_dir / f"{prefix}duplicate_report.md"
        with open(report_path, "w", encoding="utf-8") as f:
            f.write("# Duplicate Report (v0.3.2)\n\n")
            f.write(f"## Summary\n\n")
            f.write(f"- **Total input**: {len(unique_records) + len(duplicate_records)}\n")
            f.write(f"- **Unique records**: {len(unique_records)}\n")
            f.write(f"- **Confirmed duplicates**: {len(duplicate_records)}\n")
            f.write(f"- **Potential duplicates flagged**: {len(self.potential_duplicates)}\n\n")
            f.write("## Confirmed Dedup Thresholds\n\n")
            f.write(f"- L3: Title similarity >= {self.CONFIRMED_THRESHOLD_L3} + same year\n")
            f.write(f"- L4: Title similarity >= {self.CONFIRMED_THRESHOLD_L4} + same first author + year ±1\n")
            f.write(f"- L5: DOI missing + title similarity >= {self.CONFIRMED_THRESHOLD_L5} + same journal + year\n\n")
            f.write("## Note\n")
            f.write("- Matches below confirmed thresholds are flagged as `potential_duplicate`\n")
            f.write("- Potential duplicates go to `manual_review_pool` — researcher must decide\n")
            f.write("- No records are auto-removed based on fuzzy matching alone\n\n")

            if self.stats:
                f.write("## Level Breakdown\n\n")
                f.write(f"- Level 1 (DOI): {self.stats.get('level_1_doi_duplicates', 0)}\n")
                f.write(f"- Level 2 (Title exact): {self.stats.get('level_2_title_duplicates', 0)}\n")
                f.write(f"- Level 3 (Title>=.94+Yr): {self.stats.get('level_3_title_similarity_year_duplicates', 0)}\n")
                f.write(f"- Level 4 (Title>=.90+Auth+Yr±1): {self.stats.get('level_4_title_author_year_duplicates', 0)}\n")
                f.write(f"- Level 5 (NoDOI+Title>=.88+Jrnl+Yr): {self.stats.get('level_5_doi_missing_title_journal_year_duplicates', 0)}\n")
                f.write(f"- Potential duplicates flagged: {self.stats.get('potential_duplicates_flagged', 0)}\n\n")

            if self.source_overlap:
                f.write("## Cross-Source Overlap\n\n")
                f.write(f"- Multi-source groups: {self.source_overlap.get('multi_source_groups', 0)}\n")
                for pair, count in self.source_overlap.get("cross_source_pairs", {}).items():
                    f.write(f"- {pair}: {count}\n")

            if duplicate_records:
                f.write(f"\n## Confirmed Duplicates ({len(duplicate_records)})\n\n")
                f.write("| Title | Level | Reason |\n")
                f.write("|-------|-------|--------|\n")
                for d in duplicate_records[:50]:
                    title = str(d.get("title", ""))[:60]
                    level = d.get("dedup_level", "?")
                    reason = str(d.get("dedup_reason", ""))[:80]
                    f.write(f"| {title} | L{level} | {reason} |\n")
                if len(duplicate_records) > 50:
                    f.write(f"\n*... and {len(duplicate_records) - 50} more.*\n")

            if self.potential_duplicates:
                f.write(f"\n## Potential Duplicates ({len(self.potential_duplicates)})\n\n")
                f.write("| Title A | Title B | Similarity | Reason |\n")
                f.write("|---------|---------|------------|--------|\n")
                for pp in self.potential_duplicates[:30]:
                    f.write(
                        f"| {pp.get('title_a', '')[:50]} | "
                        f"{pp.get('title_b', '')[:50]} | "
                        f"{pp.get('similarity', '')} | "
                        f"{pp.get('reason', '')[:60]} |\n"
                    )
                if len(self.potential_duplicates) > 30:
                    f.write(f"\n*... and {len(self.potential_duplicates) - 30} more.*\n")

        self.logger.info(f"Saved: {report_path}")

        # Cross-source overlap markdown
        if self.source_overlap:
            overlap_path = clean_dir / f"{prefix}cross_source_overlap.md"
            with open(overlap_path, "w", encoding="utf-8") as f:
                f.write("# Cross-Source Overlap Analysis (v0.3.2)\n\n")
                f.write("## Source Counts\n\n")
                for src, count in self.source_overlap.get("source_counts", {}).items():
                    f.write(f"- **{src}**: {count} records\n")
                f.write(f"\n## Overlap\n\n")
                f.write(f"- Confirmed groups spanning multiple sources: "
                        f"{self.source_overlap.get('multi_source_groups', 0)}/"
                        f"{self.source_overlap.get('total_groups', 0)} "
                        f"({self.source_overlap.get('overlap_rate', '0%')})\n")
                f.write(f"- Potential cross-source pairs: "
                        f"{self.source_overlap.get('potential_cross_source_pairs', 0)}\n\n")
                f.write("### Pairwise Overlap\n\n")
                for pair, count in self.source_overlap.get("cross_source_pairs", {}).items():
                    f.write(f"- {pair}: {count} shared records\n")
            self.logger.info(f"Saved: {overlap_path}")
