# 设计学文献综述工作台（Design Review Workbench）

## 概述

**设计学文献综述工作台**是一套面向设计学研究者（教师、研究生、科研人员）的**文献综述人机协同工具**，覆盖从文献检索、筛选、去重、分类、开放获取管理，到AI辅助精读、主题分析和综述写作的全流程。

系统以本地 Streamlit 可视化工作台的形式运行，底层调用 OpenAlex、Crossref、Semantic Scholar 等免费开放学术 API 进行文献检索，并通过**人机协同**模式完成AI精读：用户在界面中获取提示词 → 提交给 Claude / DeepSeek → 将AI输出粘贴回系统 → 自动验证和导入。

### 适用场景

- **设计学及相关交叉学科**的系统文献综述
- SSCI / AHCI / Scopus 期刊论文的文献计量分析
- 博士/硕士论文的文献综述章节
- 设计教育、人机交互、服务设计、产品设计等领域的 scoping review

### 检索数据库

| 数据库 | 说明 |
|--------|------|
| **OpenAlex** | 全球开放学术文献元数据索引，收录2.5亿+学术成果 |
| **Crossref** | 学术出版物DOI注册与元数据服务 |
| **Semantic Scholar** | AI驱动的语义学术检索，含引文分析 |

## 系统截图

启动后访问 http://localhost:8501 即可看到以下9个页面：

1. **项目总览** — 全局项目仪表盘，显示各项目阶段和快捷操作
2. **新建综述项目** — 创建新项目并运行完整检索流程
3. **文献检索进度** — 查看15个阶段的进度和报告
4. **文献库管理** — 多标签页的文献数据表格，支持筛选导出
5. **PDF与开放获取管理** — OA PDF状态管理、下载和手动上传
6. **AI精读工作台** — 10批次精读提示词管理和AI输出导入
7. **文献分析结果** — PRISMA流程图、图表、7类综合矩阵
8. **综述写作工作台** — 章节大纲、写作提示词和草稿编辑器
9. **系统设置** — API密钥状态和流程参数配置

## 快速开始

### 环境要求

- **操作系统**：Windows 10/11（macOS/Linux 也可通过命令行使用）
- **Python**：3.10 或更高版本
- **网络**：需要能访问 OpenAlex、Crossref 等国际学术API

### 安装与启动（Windows）

1. **安装 Python**
   - 访问 [python.org](https://www.python.org/downloads/) 下载安装
   - 安装时务必勾选 **"Add Python to PATH"**

2. **安装依赖**
   - 双击运行 `安装依赖.bat`
   - 等待提示"依赖安装完成"

3. **配置 API 密钥（可选）**
   - 将 `.env.example` 复制为 `.env`
   - 填写相应密钥（非必需，但建议配置 Unpaywall Email）

4. **启动系统**
   - 双击运行 `启动文献综述工作台.bat`
   - 浏览器将自动打开，如未打开请访问 http://localhost:8501

### 命令行启动（macOS / Linux）

```bash
# 安装依赖
pip install -r requirements.txt

# 启动工作台
streamlit run streamlit_app.py
```

## 工作流程

### 第一阶段：项目创建与文献检索

1. 进入 **"新建综述项目"**，填写研究方向关键词、综述类型、写作语言、年份范围等
2. 选择检索数据库（推荐同时勾选 OpenAlex 和 Crossref）
3. 点击 **"开始完整真实检索"**，系统将自动完成以下操作：

```
检索 → 去重 → OA检查 → 真实性校验 → 相关性评分 → 分类 → PRISMA图表 → 候选文献池生成
```

### 第二阶段：文献筛选与管理

在 **"文献库管理"** 中查看和筛选候选文献：
- **最终候选文献池**：通过筛选的高质量文献
- **AI精读文献池**：按优先级排序的50篇重点文献
- **人工复核文献池**：需要人工判断的边界文献
- **已排除文献池**：不符合纳入标准的文献

### 第三阶段：AI辅助精读

1. 进入 **"AI精读工作台"**
2. 共10批50篇文献，每批5篇
3. 点击各批次的 **"查看提示词"**，复制内容
4. 将提示词提交给 Claude App / DeepSeek 等AI服务
5. AI返回JSON结果后，点击 **"粘贴AI输出"** 将结果粘贴回系统
6. 所有批次完成后，点击 **"验证AI输出"** 检查数据完整性

### 第四阶段：分析与写作

- **"文献分析结果"**：查看PRISMA流程图、主题综合矩阵、方法矩阵、研究不足矩阵等
- **"综述写作工作台"**：使用AI生成的大纲和写作提示词逐节撰写综述

## 项目结构

```
Design_Review_Workflow/
├── streamlit_app.py          # Streamlit 主入口
├── 启动文献综述工作台.bat      # Windows 一键启动
├── 安装依赖.bat               # 依赖安装脚本
├── 快速开始_中文.md           # 中文快速入门指南
├── README_中文.md             # 本文件
├── requirements.txt           # Python 依赖
├── ui/                        # Streamlit 界面模块
│   ├── i18n.py               # 中英文翻译映射表
│   ├── ui_utils.py           # 通用工具函数
│   ├── project_status.py     # 项目状态管理
│   ├── components/           # 可复用UI组件
│   │   ├── project_selector.py
│   │   ├── progress_tracker.py
│   │   ├── status_badge.py
│   │   ├── editable_table.py
│   │   ├── file_viewer.py
│   │   └── metric_cards.py
│   └── pages/                # 9个功能页面
│       ├── dashboard.py
│       ├── new_project.py
│       ├── search_pipeline.py
│       ├── literature_manager.py
│       ├── pdf_manager.py
│       ├── ai_reading_workspace.py
│       ├── analysis_viewer.py
│       ├── writing_workspace.py
│       └── settings.py
├── src/                       # 后端业务逻辑（CLI）
├── scripts/                   # 可执行脚本
├── tests/                     # 测试
└── projects/                  # 综述项目数据（自动生成）
```

## 技术栈

| 层次 | 技术 |
|------|------|
| 界面框架 | Streamlit 1.36+ |
| 数据处理 | Pandas, OpenPyXL |
| 学术数据 | OpenAlex API, Crossref API, Unpaywall API |
| 文本处理 | PyYAML, Markdown, TheFuzz |
| 可视化 | Matplotlib, PRISMA SVG |
| 测试 | Pytest (197 tests) |

## 设计原则

1. **不绕过付费墙**：仅自动下载开放获取（OA）PDF
2. **不内置AI API调用**：AI精读采用人机协同模式，用户在界面与AI之间传递数据
3. **本地单机运行**：不需要云端部署、用户登录或服务器
4. **不修改现有CLI**：Streamlit工作台是对已有命令行的封装，不破坏原有功能
5. **英文内部字段保持不变**：底层数据结构、文件名、pipeline保持不变

## 当前版本限制

- AI精读需手动将提示词传递给外部AI服务（Claude/DeepSeek）
- 写作工作台为预览版，完整写作功能计划于 v0.5 实现
- 不支持 CNKI（中国知网）直接检索（可通过本地导入功能导入）
- 仅支持单项目管理，暂不支持跨项目对比

## 版本历史

| 版本 | 日期 | 主要更新 |
|------|------|----------|
| v0.4.3 | 2026-06-28 | 中文界面本地化、一键启动器、中文用户文档 |
| v0.4.2 | 2026-06-28 | Streamlit 9页可视化工作台、项目状态追踪、文件自检测 |
| v0.4.1 | 2026-06 | CLI 完整流程、AI精读提示词生成、候选池分类 |
| v0.4.0 | 2026 | 文献检索、去重、元数据获取、基础分析 |

## 后续计划 (v0.5)

- 集成 AI API 直接调用（Claude / DeepSeek）
- 增强写作工作台：实时编辑、版本历史、逐节AI辅助
- 跨项目对比分析
- 更多可视化图表类型
- 阅读卡片（Reading Card）编辑器

## 许可证

本系统仅用于学术研究和教育目的。

## 联系方式

如有问题或建议，请通过项目所在平台联系开发者。
