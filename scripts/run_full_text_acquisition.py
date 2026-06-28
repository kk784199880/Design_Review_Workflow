#!/usr/bin/env python3
"""
Run the full-text acquisition cascade for a Design Review project (v0.4.5).

Queries legal OA sources to determine reading level per paper:
  Unpaywall → CORE → OpenAlex → Semantic Scholar → Crossref → Publisher

Usage:
    python scripts/run_full_text_acquisition.py --project-dir "projects/<project_name>"
    python scripts/run_full_text_acquisition.py --project-dir "projects/<project_name>" --unpaywall-email "your@email.com"
    python scripts/run_full_text_acquisition.py --project-dir "projects/<project_name>" --download-oa
    python scripts/run_full_text_acquisition.py --project-dir "projects/<project_name>" --run-audit

IMPORTANT: Only legal OA sources are used. No paywall bypass, no Sci-Hub,
no batch database PDF downloading. Non-OA papers are correctly downgraded
to abstract_only or metadata_only.
"""

import argparse
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.full_text_acquisition_manager import FullTextAcquisitionManager
from src.audit_sampler import AuditSampler
from src.utils import setup_logging
from src.config_loader import get_config


def main():
    parser = argparse.ArgumentParser(
        description="Run full-text acquisition cascade (v0.4.5)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python scripts/run_full_text_acquisition.py --project-dir "projects/my_project"
  python scripts/run_full_text_acquisition.py --project-dir "projects/my_project" --unpaywall-email "me@univ.edu"
  python scripts/run_full_text_acquisition.py --project-dir "projects/my_project" --download-oa --run-audit
        """,
    )

    parser.add_argument(
        "--project-dir",
        required=True,
        type=Path,
        help="Path to the project directory",
    )
    parser.add_argument(
        "--unpaywall-email",
        default=None,
        help="Email for Unpaywall API (optional, enables Unpaywall source)",
    )
    parser.add_argument(
        "--download-oa",
        action="store_true",
        default=False,
        help="Download OA PDFs for records with legal full-text URLs",
    )
    parser.add_argument(
        "--run-audit",
        action="store_true",
        default=False,
        help="Run stratified audit sampling after acquisition",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Custom output path for the acquisition report",
    )

    args = parser.parse_args()

    if not args.project_dir.exists():
        print(f"[错误] 项目目录不存在: {args.project_dir}")
        sys.exit(1)

    setup_logging("INFO")

    # Load AI reading pool
    pool_path = args.project_dir / "07_candidate_pools" / "ai_reading_pool.xlsx"
    if not pool_path.exists():
        print(f"[错误] AI精读文献池文件不存在: {pool_path}")
        print("请先运行候选文献池构建流程。")
        sys.exit(1)

    import pandas as pd

    records = pd.read_excel(pool_path).to_dict(orient="records")
    print(f"已加载 {len(records)} 条记录从 {pool_path}")

    # Get Unpaywall email from args or .env
    unpaywall_email = args.unpaywall_email
    if not unpaywall_email:
        try:
            config = get_config()
            unpaywall_email = config.get("unpaywall_email", "")
        except Exception:
            pass

    # Run acquisition
    print("\n开始全自动合法全文获取...")
    print("查询链: Unpaywall → CORE → OpenAlex → Semantic Scholar → Crossref → 出版社页面")
    print("-" * 60)

    manager = FullTextAcquisitionManager(args.project_dir, unpaywall_email)
    records = manager.run_full_acquisition(records, download_oa=args.download_oa)

    # Save results
    report_path = manager.save_acquisition_report(args.output)
    results_path = manager.save_acquisition_results(records)

    # Print summary
    print()
    print("=" * 60)
    print("  全文获取完成")
    print("=" * 60)
    print(f"  文献总数:        {manager.stats['total']}")
    print(f"  全文链接可用:    {manager.stats['full_text_url_available']}")
    print(f"  仅摘要可用:      {manager.stats['abstract_only']}")
    print(f"  仅元数据可用:    {manager.stats['metadata_only']}")
    print(f"  全文无法获取:    {manager.stats['inaccessible_full_text']}")
    print(f"  已排除:          {manager.stats['excluded']}")
    print(f"  查询错误:        {manager.stats['errors']}")
    print()
    print("  来源分布:")
    for source, count in manager.stats["by_source"].items():
        if count > 0:
            print(f"    {source}: {count}")
    print()
    print(f"  报告已保存至: {report_path}")
    print(f"  详细结果已保存至: {results_path}")

    # Optional audit
    if args.run_audit:
        print()
        print("=" * 60)
        print("  分层抽样审计")
        print("=" * 60)

        sampler = AuditSampler(args.project_dir)
        sample = sampler.run_stratified_sample(records)
        brief_path = sampler.save_audit_brief()
        print(f"  抽样总数: {len(sample)}/{len(records)}")
        print(f"  审计简报已保存至: {brief_path}")

    print()
    print("注意: 仅查询了合法开放获取来源。非OA文献已正确降级。")
    print("      未使用 Sci-Hub 或任何非法下载渠道。")


if __name__ == "__main__":
    main()
