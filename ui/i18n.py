"""
Chinese/English localization mappings for the Streamlit workbench.

Default language: zh_CN. All display strings are defined here so that
future multi-language support can be added by switching language = "en".

Usage:
    from ui.i18n import T, STAGE_CN, STATUS_CN, PAGE_CN
    label = STAGE_CN.get(stage_key, stage_key)
"""

language = "zh_CN"

# ---------------------------------------------------------------------------
# Page names — sidebar navigation
# ---------------------------------------------------------------------------
PAGE_CN = {
    "Dashboard": "项目总览",
    "New Review Project": "新建综述项目",
    "Search Pipeline": "文献检索进度",
    "Literature Manager": "文献库管理",
    "PDF / OA Manager": "PDF与开放获取管理",
    "AI Reading Workspace": "AI精读工作台",
    "Analysis Viewer": "文献分析结果",
    "Writing Workspace": "综述写作工作台",
    "Settings": "系统设置",
}

# ---------------------------------------------------------------------------
# Pipeline stage display names (internal key → Chinese label)
# ---------------------------------------------------------------------------
STAGE_CN = {
    "01_project_created": "01 项目已创建",
    "02_search_queries": "02 检索策略已生成",
    "03_metadata_fetch": "03 文献元数据已获取",
    "04_deduplication": "04 去重已完成",
    "05_oa_check": "05 开放获取状态已检查",
    "06_verification": "06 文献真实性校验已完成",
    "07_relevance_scoring": "07 相关性评分已完成",
    "08_classification": "08 主题/方法/理论分类已完成",
    "09_prisma": "09 PRISMA流程已生成",
    "10_visualization": "10 可视化图表已生成",
    "11_outputs": "11 文献统计分析已生成",
    "12_quality_audit": "12 数据质量审计已完成",
    "13_candidate_pools": "13 候选文献池已生成",
    "14_ai_reading_prompts": "14 批量AI精读提示词已生成",
    "15_ai_outputs_imported": "15 AI精读结果已导入",
}

# Short stage labels for dashboard cards (without number prefix)
STAGE_CN_SHORT = {
    "01_project_created": "仅创建项目",
    "02_search_queries": "检索策略已生成",
    "03_metadata_fetch": "文献元数据已获取",
    "04_deduplication": "去重已完成",
    "05_oa_check": "OA状态已检查",
    "06_verification": "文献校验已完成",
    "07_relevance_scoring": "相关性评分已完成",
    "08_classification": "分类已完成",
    "09_prisma": "PRISMA已生成",
    "10_visualization": "可视化已生成",
    "11_outputs": "统计分析已生成",
    "12_quality_audit": "质量审计已完成",
    "13_candidate_pools": "候选文献池已生成",
    "14_ai_reading_prompts": "AI提示词已生成",
    "15_ai_outputs_imported": "AI结果已导入",
}

# Stage output paths for progress tracker (Chinese labels)
STAGE_OUTPUT_CN = {
    "01_project_created": "00_project_config/topic.yaml",
    "02_search_queries": "01_search_logs/",
    "03_metadata_fetch": "02_metadata_raw/",
    "04_deduplication": "03_metadata_cleaned/real_duplicate_report.md",
    "05_oa_check": "04_pdfs/oa_status_report.md",
    "06_verification": "03_metadata_cleaned/verification_report.md",
    "07_relevance_scoring": "03_metadata_cleaned/relevance_report.md",
    "08_classification": "06_analysis/real_classification_matrix.xlsx",
    "09_prisma": "06_analysis/real_prisma_flow.svg",
    "10_visualization": "06_analysis/figures/",
    "11_outputs": "06_analysis/real_literature_matrix.xlsx",
    "12_quality_audit": "06_analysis/data_quality_audit_report.md",
    "13_candidate_pools": "07_candidate_pools/",
    "14_ai_reading_prompts": "10_ai_reading/prompt_batches/",
    "15_ai_outputs_imported": "10_ai_reading/ai_outputs/",
}

# ---------------------------------------------------------------------------
# Status labels
# ---------------------------------------------------------------------------
STATUS_CN = {
    "not_started": "未开始",
    "not started": "未开始",
    "running": "运行中",
    "in_progress": "进行中",
    "in progress": "进行中",
    "completed": "已完成",
    "complete": "已完成",
    "failed": "失败",
    "error": "失败",
    "needs_manual_action": "需要人工处理",
    "needs manual action": "需要人工处理",
    "pending": "待处理",
    "warning": "警告",
    "pass": "通过",
    "passed": "通过",
    "fail": "未通过",
    "ready": "就绪",
    "skipped": "已跳过",
    "waiting": "等待中",
    "invalid": "无效",
}

# Readiness status messages
READINESS_CN = {
    "READY FOR MANUAL AI READING": "可进行人工AI精读",
    "READY_FOR_MANUAL_AI_READING_UI": "可在界面中进行人工AI精读",
    "READY_FOR_V0.5_WRITING": "可进入正文写作",
    "NOT_READY": "未准备好",
    "IN PROGRESS": "进行中",
    "READY FOR V0.5 WRITING": "可进入正文写作",
}

# ---------------------------------------------------------------------------
# Form labels
# ---------------------------------------------------------------------------
FORM_CN = {
    "Research Topic / Keywords": "研究方向关键词",
    "Review Type": "综述类型",
    "Language": "写作语言",
    "Start Year": "起始年份",
    "End Year": "结束年份",
    "Max Results Per Database": "最大检索数量",
    "Databases & Data Sources": "检索数据库与数据来源",
    "AI Reading Mode": "AI精读方式",
    "Download OA PDFs": "开放获取PDF处理方式",
    "Upload metadata file": "上传文献元数据文件",
}

# Review type options
REVIEW_TYPE_CN = {
    "Scoping Review": "范围综述（Scoping Review）",
    "Systematic Review": "系统综述（Systematic Review）",
    "Bibliometric Review": "文献计量综述（Bibliometric Review）",
    "Narrative Review": "叙述性综述（Narrative Review）",
}

# Language options
LANGUAGE_CN = {
    "English": "英文",
    "Chinese": "中文",
    "Bilingual": "中英双语",
}

# Database labels with Chinese explanations
DATABASE_CN = {
    "OpenAlex": "OpenAlex（开放学术元数据）",
    "Crossref": "Crossref（DOI与出版元数据）",
    "Semantic Scholar": "Semantic Scholar（语义学术检索）",
    "Local_Import": "本地导入",
}

# AI mode options
AI_MODE_CN = {
    "Prompt Export (recommended)": "提示词导出（推荐）",
    "API Mode (not yet available)": "API模式（暂不可用）",
    "Disabled": "禁用",
}

# OA download options
OA_OPTIONS_CN = {
    "No": "不下载",
    "Only record URLs": "仅记录OA链接",
    "Download open access PDFs only": "仅下载开放获取PDF",
}

# ---------------------------------------------------------------------------
# Button labels
# ---------------------------------------------------------------------------
BUTTON_CN = {
    "Create Project Only": "仅创建项目",
    "Generate Search Strategy": "生成检索策略",
    "Run Full Real Pipeline": "开始完整真实检索",
    "Open Project Folder": "打开项目文件夹",
    "Save Draft": "保存草稿",
    "Export Markdown": "导出Markdown",
    "Export Word": "导出Word",
    "Validate AI Outputs": "验证AI输出",
    "Import AI Outputs": "导入AI精读结果",
    "Re-run Search": "重新检索",
    "Re-run Quality": "重新质量筛选",
    "Re-run Data Audit": "重新数据审计",
    "Generate AI Reading Prompts": "生成AI精读提示词",
    "Generate AI Prompts": "生成AI提示词",
    "Run Validation": "运行验证",
    "Export filtered view to Excel": "导出当前筛选结果",
    "View Prompt": "查看提示词",
    "Copy Prompt": "复制提示词",
    "Paste AI Output": "粘贴AI输出",
    "Save Output": "保存输出",
    "View Output": "查看输出",
    "Save Settings": "保存设置",
    "Reload Saved Draft": "重新加载草稿",
    "Check OA via Unpaywall": "通过Unpaywall检查OA状态",
    "Download OA PDFs": "下载OA PDF",
    "Refresh PDF Status": "刷新PDF状态",
    "Open PDF Folder": "打开PDF文件夹",
    "Download": "下载",
}

# ---------------------------------------------------------------------------
# Table column display names (internal → Chinese)
# ---------------------------------------------------------------------------
COLUMN_CN = {
    "title": "题名",
    "Title": "题名",
    "authors": "作者",
    "Authors": "作者",
    "year": "年份",
    "Year": "年份",
    "journal": "期刊/来源",
    "Journal": "期刊/来源",
    "Journal / Venue": "期刊/来源",
    "doi": "DOI",
    "DOI": "DOI",
    "Source Database": "数据来源",
    "source_database": "数据来源",
    "Relevance Level": "相关性等级",
    "Relevance_Level": "相关性等级",
    "Initial Screening Decision": "初筛决定",
    "Verification Status": "校验状态",
    "verification_status": "校验状态",
    "Review Theme": "综述主题",
    "Review_Theme": "综述主题",
    "Research Method": "研究方法",
    "Research_Method": "研究方法",
    "Theory / Framework": "理论/框架",
    "theory_framework": "理论/框架",
    "AI Reading Priority": "AI精读优先级",
    "ai_reading_priority": "AI精读优先级",
    "OA PDF URL": "开放获取PDF链接",
    "pdf_url": "开放获取PDF链接",
    "open_access_status": "开放获取状态",
    "Manual Decision": "人工决定",
    "Notes": "备注",
    "notes": "备注",
    "keywords": "关键词",
    "abstract": "摘要",
    "publication_date": "出版日期",
    "type": "类型",
}

# ---------------------------------------------------------------------------
# Filter labels
# ---------------------------------------------------------------------------
FILTER_CN = {
    "Filter: Relevance_Level": "按相关性筛选",
    "Filter: Review_Theme": "按主题筛选",
    "Filter: Research_Method": "按方法筛选",
    "Filter: source_database": "按数据库筛选",
    "Filter: open_access_status": "按开放获取状态筛选",
    "Filter: year": "按年份筛选",
    "Search (title / abstract)": "搜索题名/摘要关键词",
    "Search title / abstract": "搜索题名/摘要关键词",
    "Visible columns": "显示列",
    "All": "全部",
}

# ---------------------------------------------------------------------------
# Messages & prompts
# ---------------------------------------------------------------------------
MESSAGES_CN = {
    "no_projects": "暂无项目，请先新建综述项目。",
    "no_projects_create": "请前往 **新建综述项目** 创建您的第一个文献综述。",
    "no_candidate_pools": "未找到候选文献池，请先运行完整真实检索。",
    "no_ai_outputs": "尚未导入AI精读结果，请先在AI精读工作台导入JSON文件。",
    "no_batch_prompts": "未找到批量提示词，请先生成AI精读提示词。",
    "no_data": "暂无数据。",
    "file_not_available": "文件尚未生成。",
    "file_empty": "文件为空。",
    "not_yet_generated": "尚未生成。",
    "select_project": "选择项目",
    "pipeline_progress": "流程进度",
    "stages_complete": "个阶段已完成",
    "total_projects": "项目总数",
    "advanced_stage": "高级阶段项目",
    "in_progress": "进行中项目",
    "ready_for_writing": "可写作项目",
    "current_stage": "当前阶段",
    "records": "文献数",
    "last_modified": "最后修改",
    "details_quick_actions": "详情与快捷操作",
    "created": "创建时间",
    "path": "路径",
    "reports_logs": "报告与日志",
    "actions": "操作",
    "pool_overview": "文献池概览",
    "final_candidate_pool": "最终候选文献池",
    "ai_reading_pool": "AI精读文献池",
    "manual_review": "人工复核",
    "excluded": "已排除",
    "oa_available": "OA可用",
    "oa_pdf_url": "OA PDF链接",
    "downloaded_pdfs": "已下载PDF",
    "manual_uploads": "手动上传",
    "batch_prompts": "批量提示词",
    "ai_output_files": "AI输出文件",
    "valid_json": "有效JSON",
    "cards_imported": "已导入卡片",
    "chapter": "章节",
    "select_chapter": "选择章节",
    "draft_content": "草稿内容（Markdown）",
    "getting_started_title": "使用流程",
    "getting_started": "使用流程",
    "prisma_flow": "PRISMA流程图（系统综述筛选流程）",
    "charts_figures": "图表与可视化",
    "statistics": "描述性统计",
    "theme_synthesis": "主题综合矩阵",
    "method_matrix": "方法矩阵",
    "theory_matrix": "理论/框架矩阵",
    "research_gaps": "研究不足矩阵",
    "future_agenda": "未来研究议程",
    "design_relevance": "设计学相关性",
    "evidence_index": "证据索引",
    "oa_warning": "仅自动下载开放获取（OA）PDF，不绕过数据库权限。",
    "placeholder_writing": "本页面为预览版，完整写作功能计划于 v0.5 实现。",
    "no_charts": "图表尚未生成。",
    "no_statistics": "描述性统计数据尚未生成。",
    "matrix_not_generated": "矩阵尚未生成，请先导入AI精读结果。",
    "evidence_map_not_generated": "证据映射尚未生成。",
    "outline_not_generated": "大纲尚未生成，请先导入AI精读结果。",
    "prompt_not_generated": "写作提示词尚未生成。",
    "api_key_configured": "已配置",
    "api_key_not_configured": "未配置",
    "no_env_file": "未找到 .env 文件。请将 .env.example 复制为 .env 并填写您的API密钥。",
    "view_env_example": "查看 .env.example",
    "settings_saved": "设置已保存，重启应用后生效。",
    "project_created": "项目创建成功！",
    "pipeline_completed": "完整流程执行成功！",
    "pipeline_error": "流程执行中遇到错误，请查看上方日志。",
    "go_to_pipeline": "请前往 **文献检索进度** 或 **文献库管理** 查看结果。",
    "enter_topic": "请输入研究方向关键词。",
    "select_database": "请至少选择一个检索数据库或数据来源。",
    "project_creation_failed": "项目创建失败",
    "search_strategy_generated": "检索策略已生成！",
    "search_strategy_failed": "检索策略生成失败",
    "search_strategy_saved": "检索策略已保存至",
    "running_pipeline": "正在运行完整流程...",
    "pipeline_output": "流程输出",
    "live_pipeline_log": "实时流程日志（滚动查看）：",
    "creating_project": "正在创建项目...",
    "generating_search_strategy": "正在生成检索策略...",
    "prompts_generated": "提示词已生成！",
    "import_complete": "导入完成！",
    "import_failed": "导入失败",
    "validation_failed": "验证失败",
    "saved_to": "已保存至",
    "exported_to": "已导出至",
    "uploaded_saved": "上传文件已保存至",
    "all_literature": "全部文献",
    "final_pool": "最终候选文献池",
    "ai_pool": "AI精读文献池",
    "manual_pool": "人工复核文献池",
    "excluded_pool": "已排除文献池",
    "no_data_in_pool": "中暂无数据，请先运行完整流程。",
    "showing_records": "显示",
    "records_filtered_from": "条记录（筛选自",
    "records_total": "条）",
    "records_in": "条记录，来自",
    "needs_manual_check": "需人工复核",
    "no_output": "无输出",
    "invalid_json": "JSON无效",
    "batch": "批次",
    "prompt": "提示词",
    "output": "输出",
    "cards": "卡片",
    "check": "需检查",
    "ok": "正常",
    "waiting": "等待中",
    "manual_pdf_upload": "手动上传PDF",
    "register_manual_pdf": "登记手动获取的PDF文件，仅记录文件路径。",
    "per_record_oa": "逐条OA状态",
    "oa_status_report": "OA状态报告",
    "additional_resources": "附加资源",
    "section_evidence_map": "章节证据映射",
    "full_outline_en": "完整大纲（英文）",
    "full_outline_cn": "完整大纲（中文）",
    "draft_editor": "草稿编辑器",
    "outline": "大纲",
    "writing_prompt": "写作提示词",
    "draft": "草稿",
    "configuring_pipeline": "配置文献综述参数并启动流程。",
    "research_topic_scope": "1. 研究方向与范围",
    "data_sources": "2. 检索数据库与数据来源",
    "ai_reading_setup": "3. AI精读设置",
    "project_actions": "4. 操作",
    "create_first_then_run": "请先创建项目，然后可选择性运行后续流程。",
    "api_key_status": "API密钥状态",
    "environment_file": "环境配置文件",
    "pipeline_defaults": "流程默认参数",
    "quick_settings_edit": "快速设置修改",
    "edit_and_save": "修改以下参数后点击 **保存设置** 写入 `.env` 文件。",
    "max_results_per_source": "每库最大检索数",
    "ai_batch_size": "AI批处理大小",
    "ai_provider": "AI服务提供商",
    "default_language": "默认语言",
    "log_level": "日志级别",
    "project_root": "项目根目录",
    "readiness_status": "就绪状态",
    "batch_status": "批次状态",
    "settings_page": "管理API密钥与流程配置。",
    "pipeline_progress_detail": "查看流程进度、报告，并可重新运行各阶段。",
    "track_pipeline_progress": "跟踪流程进度、查看报告、重新运行阶段。",
}

# ---------------------------------------------------------------------------
# Getting started guide (displayed on dashboard when no projects)
# ---------------------------------------------------------------------------
GETTING_STARTED_STEPS = [
    "新建综述项目",
    "设置研究方向、年份、数据库和综述类型",
    '点击「开始完整真实检索」',
    '在「文献检索进度」查看进度',
    '在「文献库管理」检查候选文献',
    '在「AI精读工作台」复制提示词给 Claude / DeepSeek',
    "将 AI 输出粘贴回系统并验证",
    '在「文献分析结果」查看主题矩阵、方法矩阵和研究不足',
    '在「综述写作工作台」逐节生成和修改论文草稿',
    "导出 Word / Markdown",
]

# ---------------------------------------------------------------------------
# Topic presets (v0.4.6)
# ---------------------------------------------------------------------------
TOPIC_PRESETS_CN = {
    "Generative AI in Design Education": {
        "label": "生成式AI在设计教育中的应用",
        "keywords": (
            "generative AI, design education, AI-assisted design pedagogy, "
            "AI design tools in education, human-AI co-creation, creativity, "
            "design process, design learning, design thinking, AI literacy"
        ),
        "exclude_keywords": "",
        "description": "聚焦生成式AI在设计教育领域的教学、学习、创造力与设计过程。",
    },
    "Sustainable Industrial Design": {
        "label": "工业设计视角下的可持续设计",
        "keywords": (
            "sustainable product design, industrial design, product design, "
            "eco-design, ecodesign, design for sustainability, "
            "circular product design, lifecycle design, life cycle assessment, "
            "product-service system, repairability, durability, "
            "material circularity, sustainable materials, "
            "design for disassembly, design for longevity"
        ),
        "exclude_keywords": (
            "architecture, urban planning, urban design, landscape, "
            "building, construction, city, regional planning, "
            "civil engineering, environmental engineering, "
            "green building, smart city"
        ),
        "description": (
            "限制在工业设计、产品设计、生态设计、循环产品设计方向，"
            "尽量排除建筑、城市、景观、环境工程文献。"
        ),
    },
}

# ---------------------------------------------------------------------------
# Full-text acquisition strategy options (v0.4.6)
# ---------------------------------------------------------------------------
FULL_TEXT_STRATEGY_CN = {
    "record_urls_only": "仅记录OA链接（不下载）",
    "download_oa_pdfs": "自动下载开放获取PDF",
    "full_cascade": "自动穷尽开放全文来源",
    "auto_downgrade": "全自动模式：无全文则降级为摘要级阅读",
}

# ---------------------------------------------------------------------------
# 5-step workflow labels (v0.4.6)
# ---------------------------------------------------------------------------
WORKFLOW_STEPS_CN = [
    {
        "number": "Step 1",
        "title": "选题与检索设置",
        "description": "输入研究方向、设置年份、数据库、综述类型和语言，生成检索策略。",
        "stage_keys": ["01_project_created", "02_search_queries"],
    },
    {
        "number": "Step 2",
        "title": "真实文献检索",
        "description": "OpenAlex / Crossref / Semantic Scholar 检索、DOI校验、去重、相关性评分、候选文献池生成。",
        "stage_keys": ["03_metadata_fetch", "04_deduplication", "05_oa_check",
                        "06_verification", "07_relevance_scoring", "08_classification",
                        "09_prisma", "10_visualization", "11_outputs",
                        "12_quality_audit", "13_candidate_pools"],
    },
    {
        "number": "Step 3",
        "title": "全文获取与证据分级",
        "description": "自动查找OA全文、自动下载合法开放PDF、无全文自动降级为摘要级阅读。生成全文/摘要/元数据分布。",
        "stage_keys": ["full_text_acquisition"],
    },
    {
        "number": "Step 4",
        "title": "AI精读与文献分析",
        "description": "生成AI批量提示词、用户复制到Claude/DeepSeek、导入AI输出JSON、验证幻觉、生成文献卡片和综合矩阵。",
        "stage_keys": ["14_ai_reading_prompts", "15_ai_outputs_imported"],
    },
    {
        "number": "Step 5",
        "title": "综述写作与导出",
        "description": "生成大纲、分章节生成草稿、用户修改、导出Word/Markdown。",
        "stage_keys": ["writing"],
    },
]

# ---------------------------------------------------------------------------
# Evidence transparency labels (v0.4.6)
# ---------------------------------------------------------------------------
EVIDENCE_LABELS_CN = {
    "title": "真实性证据面板",
    "sample_data_warning": "当前包含样例数据，不能用于正式综述写作。",
    "real_data_confirmed": "真实检索数据（sample data count = 0）",
    "api_source_counts": "数据库返回结果",
    "raw_files": "原始数据文件",
    "doi_validation": "DOI校验",
    "dedup_results": "去重结果",
    "year_validation": "年份检查",
    "literature_pools": "文献池",
    "full_text_acquisition": "全文获取",
    "ai_status": "AI精读状态",
    "ai_not_completed": "当前尚未完成AI精读。系统只生成了提示词，还没有读取文献内容。",
    "abstract_warning": "当前多数文献为摘要级阅读，不能作为强证据支撑核心结论。",
    "why_fast": "为什么流程很快完成？",
    "why_fast_explanation": (
        "1. 元数据检索阶段通常很快，因为系统只请求题录、DOI、摘要和期刊信息。\n\n"
        "2. 生成候选池、PRISMA图和提示词是本地计算，所以速度也很快。\n\n"
        "3. 真正耗时的是：开放全文获取、AI精读、人工抽检、论文正文修改。\n\n"
        "4. 如果尚未导入 AI 输出，不能认为文献已经被精读。\n\n"
        "5. 如果没有全文，只能做摘要级阅读。"
    ),
}

# ---------------------------------------------------------------------------
# Next-step suggestion labels (v0.4.6)
# ---------------------------------------------------------------------------
NEXT_STEP_SUGGESTIONS_CN = {
    "title": "下一步建议",
    "not_started": "请先在新建综述项目中设置关键词并开始检索。",
    "need_full_text": "建议进入 PDF与开放获取管理，点击「全自动获取并分级」。",
    "need_ai_reading": "建议进入 AI精读工作台，复制批量提示词给 Claude / DeepSeek，并导入JSON结果。",
    "ai_not_imported": "当前不能进入正式写作，因为文献尚未被AI精读。",
    "ready_for_writing": "可以进入文献分析结果和综述写作工作台。",
    "ready_for_analysis": "可以进入文献分析结果查看主题矩阵和证据索引。",
}

# ---------------------------------------------------------------------------
# User/Developer mode labels (v0.4.6)
# ---------------------------------------------------------------------------
DISPLAY_MODE_CN = {
    "title": "显示模式",
    "user_mode": "用户模式",
    "developer_mode": "开发者模式",
    "user_mode_desc": "隐藏技术路径和原始文件名，用中文解释流程，只显示主按钮和关键指标。",
    "developer_mode_desc": "显示文件路径、日志、脚本名称和原始字段。",
}

# ---------------------------------------------------------------------------
# Abbreviation explanations (keep English terms, add Chinese explanation)
# ---------------------------------------------------------------------------
ABBREVIATIONS_CN = {
    "SSCI": "SSCI（社会科学引文索引）",
    "AHCI": "AHCI（艺术与人文学科引文索引）",
    "Scopus": "Scopus（全球最大同行评审文献摘要数据库）",
    "DOI": "DOI（数字对象唯一标识符）",
    "PRISMA": "PRISMA流程图（系统综述筛选流程标准）",
    "OpenAlex": "OpenAlex（开放学术元数据平台）",
    "Crossref": "Crossref（DOI与出版元数据注册机构）",
    "Semantic Scholar": "Semantic Scholar（语义学术检索平台）",
    "Unpaywall": "Unpaywall（开放获取全文查询服务）",
    "PDF": "PDF（便携式文档格式）",
    "JSON": "JSON（AI输出的结构化数据格式）",
    "Markdown": "Markdown（轻量级标记语言）",
    "Claude": "Claude（Anthropic出品的AI助手）",
    "DeepSeek": "DeepSeek（深度求索出品的AI助手）",
    "API": "API（应用程序编程接口）",
    "OA": "OA（开放获取）",
}

# ---------------------------------------------------------------------------
# Full-text acquisition labels (v0.4.5)
# ---------------------------------------------------------------------------
FULL_TEXT_ACQUISITION_CN = {
    "run_acquisition": "全自动合法全文获取",
    "acquisition_report": "查看获取报告",
    "acquisition_summary": "全文获取摘要",
    "acquisition_status": "全文获取状态",
    "acquisition_source": "获取来源",
    "reading_level_distribution": "阅读级别分布",
    "full_text_available": "全文可用",
    "abstract_only": "仅摘要",
    "metadata_only": "仅元数据",
    "download_oa_pdfs": "下载OA全文",
    "acquiring": "正在获取全文...",
    "acquisition_complete": "全文获取完成",
    "acquisition_failed": "全文获取失败",
}
ACQUISITION_STATUS_CN = {
    "unchecked": "未检查",
    "full_text_downloaded": "全文已下载",
    "full_text_url_available": "全文链接可用",
    "abstract_only": "仅摘要可用",
    "metadata_only": "仅元数据可用",
    "inaccessible_full_text": "全文无法获取",
    "excluded_due_to_no_evidence": "因无证据价值已排除",
}
ACQUISITION_SOURCE_CN = {
    "unpaywall": "Unpaywall",
    "core": "CORE",
    "openalex": "OpenAlex",
    "semantic_scholar": "Semantic Scholar",
    "crossref": "Crossref",
    "publisher": "出版社页面",
    "none": "无",
}
EVIDENCE_USE_LEVEL_CN = {
    "core_evidence": "核心证据",
    "supporting_evidence": "辅助证据",
    "trend_only": "仅趋势参考",
    "metadata_only": "仅元数据参考",
    "not_for_claims": "不用于论证",
}
READING_LEVEL_CN = {
    "full_text": "全文精读",
    "abstract_only": "摘要精读",
    "metadata_only": "元数据分析",
}

# ---------------------------------------------------------------------------
# Audit labels (v0.4.5)
# ---------------------------------------------------------------------------
AUDIT_CN = {
    "run_audit": "抽样审计",
    "view_audit_results": "查看审计结果",
    "audit_brief": "审计简报",
    "audit_results": "审计结果",
    "sampled_papers": "抽样文献",
    "total_sampled": "抽样总数",
    "stratum_1": "核心证据（全部）",
    "stratum_2": "高被引文献（前25%）",
    "stratum_3": "仅摘要高影响力文献",
    "stratum_4": "低置信度文献",
    "stratum_5": "随机抽样（10%）",
    "audit_status": "审计状态",
    "confirmed": "已确认",
    "corrected": "已修正",
    "needs_review": "需复核",
    "audit_complete": "审计完成",
    "audit_failed": "审计失败",
}
