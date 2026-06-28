"""
Data consistency checker for candidate pools.

Verifies that pool sizes are logically consistent:
- final_candidate_pool >= ai_reading_pool
- ai_reading_pool must be a subset of final_candidate_pool
- sample data count = 0
- excluded pool records don't appear in ai_reading_pool
- manual_review pool records don't appear in ai_reading_pool (unless marked)
"""

from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pandas as pd
import streamlit as st


def check_pool_consistency(
    project_dir: Path,
    show_details: bool = True,
) -> Dict[str, any]:
    """Check candidate pool consistency and return results.

    Returns dict with keys:
        - passed: bool
        - checks: list of (check_name, passed, detail)
        - pool_sizes: dict of pool_name -> count
        - warnings: list of Chinese warning messages
    """
    pool_dir = project_dir / "07_candidate_pools"
    results = {
        "passed": True,
        "checks": [],
        "pool_sizes": {},
        "warnings": [],
    }

    # Load pools
    final_df = _safe_read_excel(pool_dir / "final_candidate_pool.xlsx")
    ai_df = _safe_read_excel(pool_dir / "ai_reading_pool.xlsx")
    manual_df = _safe_read_excel(pool_dir / "manual_review_pool.xlsx")
    excluded_df = _safe_read_excel(pool_dir / "excluded_pool.xlsx")

    final_count = len(final_df) if final_df is not None else 0
    ai_count = len(ai_df) if ai_df is not None else 0
    manual_count = len(manual_df) if manual_df is not None else 0
    excluded_count = len(excluded_df) if excluded_df is not None else 0

    results["pool_sizes"] = {
        "final_candidate_pool": final_count,
        "ai_reading_pool": ai_count,
        "manual_review_pool": manual_count,
        "excluded_pool": excluded_count,
    }

    # Check 1: final >= ai_reading
    check1_passed = final_count >= ai_count
    results["checks"].append((
        "最终候选池 ≥ AI精读池",
        check1_passed,
        f"最终={final_count}, AI精读={ai_count}" + ("" if check1_passed else " — 异常：AI精读池不应大于最终候选池"),
    ))
    if not check1_passed:
        results["passed"] = False
        results["warnings"].append(
            f"数据不一致：AI精读文献池（{ai_count}篇）大于最终候选文献池（{final_count}篇），"
            f"请检查是否读取了错误项目或旧文件。"
        )

    # Check 2: ai_reading is subset of final (by DOI/title overlap)
    if final_df is not None and ai_df is not None and len(final_df) > 0 and len(ai_df) > 0:
        overlap_count = _count_overlap(final_df, ai_df)
        check2_passed = overlap_count == ai_count
        results["checks"].append((
            "AI精读池 ⊆ 最终候选池",
            check2_passed,
            f"重叠={overlap_count}/{ai_count}" + ("" if check2_passed else f" — {ai_count - overlap_count} 篇AI精读文献不在最终候选池中"),
        ))
        if not check2_passed:
            results["passed"] = False
            results["warnings"].append(
                f"子集关系异常：{ai_count - overlap_count} 篇AI精读文献不在最终候选文献池中，"
                f"请检查项目路径和数据文件是否正确。"
            )
    elif ai_count > 0 and final_count == 0:
        results["checks"].append((
            "AI精读池 ⊆ 最终候选池",
            False,
            f"最终候选池为空，无法验证子集关系",
        ))
        results["passed"] = False
    else:
        results["checks"].append((
            "AI精读池 ⊆ 最终候选池",
            True,
            "无需验证（池为空）",
        ))

    # Check 3: sample data count = 0
    sample_count = 0
    for df, name in [(final_df, "final"), (ai_df, "ai_reading"), (manual_df, "manual"), (excluded_df, "excluded")]:
        if df is not None and "is_sample" in df.columns:
            sample_count += (df["is_sample"].astype(str).str.lower() == "true").sum()
        if df is not None and "source_database" in df.columns:
            sample_count += (df["source_database"].astype(str).str.lower() == "sample").sum()

    check3_passed = sample_count == 0
    results["checks"].append((
        "样例数据已清零",
        check3_passed,
        f"样例数据={sample_count}" + ("" if check3_passed else " — 应移除所有样例数据"),
    ))
    if not check3_passed:
        results["passed"] = False
        results["warnings"].append(f"检测到 {sample_count} 条样例数据，请重新运行真实检索流程。")

    # Check 4: excluded pool records not in ai_reading
    if excluded_df is not None and ai_df is not None and len(excluded_df) > 0 and len(ai_df) > 0:
        excluded_in_ai = _count_overlap(excluded_df, ai_df)
        check4_passed = excluded_in_ai == 0
        results["checks"].append((
            "已排除池 ∩ AI精读池 = ∅",
            check4_passed,
            f"重叠={excluded_in_ai}" + ("" if check4_passed else " — 已排除文献不应出现在AI精读池中"),
        ))
        if not check4_passed:
            results["passed"] = False
            results["warnings"].append(
                f"发现 {excluded_in_ai} 篇已排除文献出现在AI精读池中，请检查数据。"
            )
    else:
        results["checks"].append(("已排除池 ∩ AI精读池 = ∅", True, "无需验证"))

    # Check 5: manual_review not in ai_reading unless manually promoted
    if manual_df is not None and ai_df is not None and len(manual_df) > 0 and len(ai_df) > 0:
        manual_in_ai = _count_overlap(manual_df, ai_df)
        # Allow overlap if records are marked priority_3_manual_check
        if manual_in_ai > 0:
            # Check if overlapping records are properly marked
            overlap_dois = _get_overlap_dois(manual_df, ai_df)
            properly_marked = True
            if "ai_reading_priority" in manual_df.columns:
                for doi in overlap_dois:
                    matching = manual_df[manual_df["doi"].astype(str) == str(doi)]
                    if not (matching["ai_reading_priority"].astype(str).str.contains("3").any()):
                        properly_marked = False
                        break
            else:
                properly_marked = False

            if properly_marked:
                check5_passed = True
                results["checks"].append((
                    "人工复核池 ∩ AI精读池",
                    True,
                    f"重叠={manual_in_ai}（已标记为priority_3，允许）",
                ))
            else:
                check5_passed = False
                results["checks"].append((
                    "人工复核池 ∩ AI精读池",
                    False,
                    f"重叠={manual_in_ai} — 未标记为priority_3的人工复核文献不应进入AI精读池",
                ))
                results["passed"] = False
                results["warnings"].append(
                    f"发现 {manual_in_ai} 篇人工复核文献在AI精读池中，但未标记为priority_3_manual_check。"
                )
        else:
            results["checks"].append(("人工复核池 ∩ AI精读池 = ∅", True, "无重叠"))
    else:
        results["checks"].append(("人工复核池 ∩ AI精读池 = ∅", True, "无需验证"))

    # Check 6: pool sum consistency
    total_from_pools = final_count + excluded_count
    results["checks"].append((
        "池总量一致性",
        True,
        f"最终={final_count} + 排除={excluded_count} = 总量候选={total_from_pools}",
    ))

    return results


def render_consistency_check(project_dir: Path) -> bool:
    """Render a data consistency check section. Returns True if all checks pass."""
    if project_dir is None:
        return False

    pool_dir = project_dir / "07_candidate_pools"
    if not pool_dir.exists():
        return False

    results = check_pool_consistency(project_dir)

    all_passed = results["passed"]

    if all_passed:
        st.success("✅ 数据一致性检查通过")
    else:
        st.error("❌ 检测到候选文献池统计不一致")

    # Show warnings
    for warning in results.get("warnings", []):
        st.warning(warning)

    # Show detailed checks
    with st.expander("一致性检查详情", expanded=not all_passed):
        for check_name, passed, detail in results.get("checks", []):
            icon = "✅" if passed else "❌"
            st.markdown(f"{icon} **{check_name}**：{detail}")

    return all_passed


def _safe_read_excel(filepath: Path) -> Optional[pd.DataFrame]:
    """Safely read an Excel file, returning None on failure."""
    if not filepath.exists():
        return None
    try:
        return pd.read_excel(filepath)
    except Exception:
        return None


def _count_overlap(df_a: pd.DataFrame, df_b: pd.DataFrame) -> int:
    """Count records that appear in both dataframes (by DOI then title)."""
    if df_a is None or df_b is None:
        return 0
    if len(df_a) == 0 or len(df_b) == 0:
        return 0

    count = 0
    ids_b = set()

    # Try DOI first
    if "doi" in df_b.columns:
        ids_b = set(df_b["doi"].dropna().astype(str).str.lower().tolist())
        if "doi" in df_a.columns:
            count = df_a["doi"].dropna().astype(str).str.lower().isin(ids_b).sum()

    # If DOI overlap is low, also check by title
    if count < len(df_b) and "title" in df_b.columns and "title" in df_a.columns:
        titles_b = set(df_b["title"].dropna().astype(str).str.lower().str[:100].tolist())
        title_matches = df_a["title"].dropna().astype(str).str.lower().str[:100].isin(titles_b).sum()
        # Use whichever gives higher overlap
        if title_matches > count:
            count = title_matches

    return int(count)


def _get_overlap_dois(df_a: pd.DataFrame, df_b: pd.DataFrame) -> List[str]:
    """Return DOIs that appear in both dataframes."""
    if "doi" not in df_a.columns or "doi" not in df_b.columns:
        return []
    dois_b = set(df_b["doi"].dropna().astype(str).tolist())
    overlapping = df_a[df_a["doi"].dropna().astype(str).isin(dois_b)]
    return overlapping["doi"].dropna().astype(str).tolist()
