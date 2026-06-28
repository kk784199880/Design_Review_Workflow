"""Page 2: 新建综述项目 — create a project and run the pipeline."""

import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import streamlit as st

from src.project_manager import ProjectManager
from src.utils import get_project_root
from ui.project_status import ProjectStatus
from ui.i18n import (
    REVIEW_TYPE_CN, LANGUAGE_CN, DATABASE_CN, AI_MODE_CN, OA_OPTIONS_CN,
    TOPIC_PRESETS_CN, FULL_TEXT_STRATEGY_CN,
)


def new_project_page():
    """Redesigned new project form with 5 sections and topic presets."""
    st.title("新建综述项目")
    st.caption("配置文献综述参数并启动流程 — v0.4.7")

    # ==================================================================
    # Section 1: 研究主题
    # ==================================================================
    st.subheader("1. 研究主题")
    st.caption("输入研究方向关键词，或选择预设研究主题。")

    # Topic preset
    preset_options = ["自定义"] + list(TOPIC_PRESETS_CN.keys())
    preset_selection = st.selectbox(
        "选择预设研究主题（可选）",
        options=preset_options,
        format_func=lambda x: "自定义（手动输入）" if x == "自定义" else TOPIC_PRESETS_CN[x]["label"],
    )

    if preset_selection != "自定义":
        preset = TOPIC_PRESETS_CN[preset_selection]
        topic = st.text_input(
            "研究方向关键词",
            value=preset_selection,
            help="预设主题已自动填充关键词。",
        )
        st.caption(f"**预设关键词**：{preset['keywords']}")
        if preset.get("exclude_keywords"):
            st.caption(f"**排除关键词**：{preset['exclude_keywords']}")
        st.caption(f"**主题描述**：{preset['description']}")
    else:
        topic = st.text_input("研究方向关键词", placeholder="例如：生成式AI在设计教育中的应用")

    col1, col2 = st.columns(2)
    with col1:
        review_type_en = st.selectbox(
            "综述类型",
            options=list(REVIEW_TYPE_CN.keys()),
            index=0,
            format_func=lambda x: REVIEW_TYPE_CN.get(x, x),
        )
    with col2:
        language_en = st.selectbox(
            "写作语言",
            options=list(LANGUAGE_CN.keys()),
            index=0,
            format_func=lambda x: LANGUAGE_CN.get(x, x),
        )

    # ==================================================================
    # Section 2: 检索范围
    # ==================================================================
    st.subheader("2. 检索范围")
    st.caption("设置检索年份范围、数据库和数据量。")

    col1, col2, col3 = st.columns(3)
    with col1:
        start_year = st.number_input("起始年份", min_value=2000, max_value=2030, value=2015)
    with col2:
        end_year = st.number_input("结束年份", min_value=2000, max_value=2030, value=2026)
    with col3:
        max_results = st.number_input("最大检索数量", min_value=10, max_value=500, value=100, step=10)

    st.caption("检索数据库")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        use_openalex = st.checkbox(DATABASE_CN["OpenAlex"], value=True)
    with col2:
        use_crossref = st.checkbox(DATABASE_CN["Crossref"], value=True)
    with col3:
        use_semantic = st.checkbox(DATABASE_CN["Semantic Scholar"], value=False)
    with col4:
        use_local = st.checkbox("本地导入（上传文件）")

    databases = []
    if use_openalex:
        databases.append("OpenAlex")
    if use_crossref:
        databases.append("Crossref")
    if use_semantic:
        databases.append("Semantic Scholar")
    if use_local:
        databases.append("Local_Import")

    uploaded_file = None
    if use_local:
        uploaded_file = st.file_uploader(
            "上传文献元数据文件",
            type=["xlsx", "csv", "bib", "ris", "json"],
        )

    # ==================================================================
    # Section 3: 文献获取策略
    # ==================================================================
    st.subheader("3. 文献获取策略")
    st.caption("设置合法开放获取全文的获取方式。不会绕过任何付费墙。")

    ft_strategy = st.radio(
        "全文获取策略",
        options=list(FULL_TEXT_STRATEGY_CN.keys()),
        index=3,  # Default: auto_downgrade
        format_func=lambda x: FULL_TEXT_STRATEGY_CN.get(x, x),
        help=(
            "• 仅记录OA链接：查询各来源但不下载PDF\n"
            "• 自动下载OA PDF：查询并下载合法的开放获取全文\n"
            "• 自动穷尽来源：依次查询Unpaywall/CORE/OpenAlex/Semantic Scholar/Crossref\n"
            "• 全自动模式：有全文则下载，无全文则自动降级为摘要级阅读（推荐）"
        ),
    )

    download_oa = st.checkbox(
        "自动下载开放获取PDF（仅限合法OA来源）",
        value=(ft_strategy in ("download_oa_pdfs", "full_cascade", "auto_downgrade")),
        help="仅下载开放获取（OA）PDF，不使用任何付费墙绕过方式。",
    )

    enable_full_text_acq = st.checkbox(
        "启用全自动合法全文获取（v0.4.5）",
        value=True,
        help="自动查询Unpaywall/CORE/OpenAlex等OA来源，确定每篇文献的阅读级别。",
    )

    # ==================================================================
    # Section 4: AI精读策略
    # ==================================================================
    st.subheader("4. AI精读策略")
    st.caption("设置如何使用AI进行文献精读。")

    col1, col2 = st.columns(2)
    with col1:
        ai_mode = st.radio(
            "AI精读方式",
            options=list(AI_MODE_CN.keys()),
            index=0,
            format_func=lambda x: AI_MODE_CN.get(x, x),
            help="提示词导出：将提示词保存为 Markdown 文件，供手动提交 AI 使用。",
        )

    with col2:
        st.info(
            "**当前阶段**\n\n"
            "AI精读采用提示词导出模式：\n"
            "1. 系统生成批量提示词\n"
            "2. 用户复制到 Claude / DeepSeek\n"
            "3. 用户将AI回复JSON粘贴回系统\n"
            "4. 系统验证并导入文献卡片\n\n"
            "API直接调用模式将在后续版本实现。"
        )

    # ==================================================================
    # Section 5: 操作
    # ==================================================================
    st.subheader("5. 操作")

    col_a, col_b, col_c = st.columns(3)

    with col_a:
        create_btn = st.button("仅创建项目", type="secondary", use_container_width=True)

    with col_b:
        test_btn = st.button("先测试检索10篇", type="secondary", use_container_width=True,
                             help="仅检索10条记录，用于快速测试检索策略是否正确。")

    with col_c:
        run_btn = st.button("开始完整真实检索", type="primary", use_container_width=True,
                            disabled=not use_openalex and not use_crossref and not use_semantic)

    # ==================================================================
    # Handle actions
    # ==================================================================
    if create_btn or test_btn or run_btn:
        if not topic.strip():
            st.error("请输入研究方向关键词。")
            st.stop()

        if not databases:
            st.error("请至少选择一个检索数据库或数据来源。")
            st.stop()

        # Determine effective max_results
        effective_max = 10 if test_btn else max_results

        # Build config
        config = {
            "topic": topic.strip(),
            "language": language_en,
            "review_type": review_type_en,
            "time_range": {"start": start_year, "end": end_year},
            "databases": databases,
            "generate_cn_template": language_en in ("Chinese", "Bilingual"),
            "generate_en_template": language_en in ("English", "Bilingual"),
            "inclusion_criteria": [],
            "exclusion_criteria": [],
            "created_at": datetime.now(timezone.utc).isoformat(),
            "full_text_strategy": ft_strategy,
            "download_oa": download_oa,
            "enable_full_text_acquisition": enable_full_text_acq,
        }

        # Add preset info if used
        if preset_selection != "自定义":
            preset = TOPIC_PRESETS_CN[preset_selection]
            config["topic_preset"] = preset_selection
            config["preset_keywords"] = preset["keywords"]
            if preset.get("exclude_keywords"):
                config["preset_exclude_keywords"] = preset["exclude_keywords"]

        # Create project
        with st.status("正在创建项目...", expanded=True) as status:
            try:
                pm = ProjectManager()
                project_dir = pm.create_project(config)
                st.write(f"项目已创建：{project_dir.name}")
                st.write(f"路径：{project_dir}")

                # Initialize project_status.json
                ps = ProjectStatus(project_dir)
                ps.initialize_from_scratch(config)

                status.update(label="项目创建成功！", state="complete")
            except Exception as e:
                status.update(label="项目创建失败", state="error")
                st.error(str(e))
                st.stop()

        st.success(f"项目已创建：`{project_dir.name}`")

        # Save uploaded file if any
        if use_local and uploaded_file is not None:
            import_dir = project_dir / "02_metadata_raw"
            import_dir.mkdir(exist_ok=True)
            filepath = import_dir / uploaded_file.name
            filepath.write_bytes(uploaded_file.getvalue())
            st.info(f"上传文件已保存至：{filepath}")

        # Generate search strategy
        if test_btn or run_btn:
            with st.status("正在生成检索策略...", expanded=True) as status:
                try:
                    from src.query_builder import QueryBuilder
                    qb = QueryBuilder()
                    queries = qb.build_all_queries(
                        topic=topic.strip(),
                        time_range={"start": start_year, "end": end_year} if (start_year or end_year) else None,
                    )
                    save_path = qb.save_search_strategy(queries, project_dir)
                    st.write(f"检索策略已保存至：{save_path}")
                    ps = ProjectStatus(project_dir)
                    ps.update_stage("02_search_queries", "complete")
                    status.update(label="检索策略已生成！", state="complete")
                except Exception as e:
                    status.update(label="检索策略生成失败", state="error")
                    st.error(str(e))

        # Run pipeline
        if test_btn or run_btn:
            args = [
                str(get_project_root() / "scripts" / "run_full_real_pipeline.py"),
                "--topic", topic.strip(),
                "--review-type", review_type_en,
                "--start-year", str(start_year),
                "--end-year", str(end_year),
                "--max-results", str(effective_max),
                "--language", language_en,
                "--databases", ",".join(databases),
            ]
            if download_oa:
                args.append("--download-oa")

            if test_btn:
                action_label = "测试检索（10篇）"
            else:
                action_label = "完整真实检索"

            st.subheader("流程输出")
            st.caption(f"实时{action_label}日志（滚动查看）：")

            with st.status(f"正在运行{action_label}...", expanded=True) as status:
                cmd = [sys.executable] + args
                process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1,
                    cwd=str(get_project_root()),
                )

                all_lines = []
                for line in iter(process.stdout.readline, ""):
                    if line:
                        all_lines.append(line)
                        status.write(line.strip())

                process.wait(timeout=900)

                if process.returncode == 0:
                    status.update(label=f"{action_label}执行完成！", state="complete")
                    st.success(f"{action_label}执行成功！")

                    # Update project status
                    ps = ProjectStatus(project_dir)
                    for stage in [
                        "03_metadata_fetch", "04_deduplication", "05_oa_check",
                        "06_verification", "07_relevance_scoring", "08_classification",
                        "09_prisma", "10_visualization", "11_outputs",
                        "12_quality_audit", "13_candidate_pools",
                    ]:
                        ps.update_stage(stage, "complete")
                else:
                    status.update(label=f"{action_label}遇到错误", state="error")
                    st.error("流程执行中遇到错误，请查看上方日志。")
                    st.code("\n".join(all_lines[-30:]))

            if test_btn:
                st.info("测试检索完成！请检查检索结果是否符合预期，然后使用「开始完整真实检索」进行正式检索。")
            else:
                st.info("请前往 **研究流程总控台** 或 **文献检索进度** 查看结果。")
