"""Page 6: AI精读工作台 — manage batch prompts, AI outputs, and validation."""

import json
import subprocess
import sys
from pathlib import Path

import streamlit as st

from ui.ui_utils import (
    find_file, find_all_files, safe_load_md, safe_load_json, safe_load_excel,
    get_project_root,
)
from ui.components.project_selector import project_selector
from ui.components.status_badge import status_badge
from ui.components.metric_cards import render_metric_row
from ui.i18n import READINESS_CN


def ai_reading_workspace_page():
    """AI reading workspace: batches, import, validate."""
    st.title("AI精读工作台")
    st.caption("管理批量提示词、导入AI输出、运行验证。")

    project_dir = project_selector()
    if project_dir is None:
        return

    ai_dir = project_dir / "10_ai_reading"
    prompt_dir = ai_dir / "prompt_batches"
    outputs_dir = ai_dir / "ai_outputs"

    # --- Overall Status ---
    st.subheader("就绪状态")
    _render_readiness_status(project_dir, ai_dir, prompt_dir, outputs_dir)

    st.markdown("---")

    # --- Batch Table ---
    st.subheader("批次状态")

    batches = _collect_batch_info(prompt_dir, outputs_dir)
    if batches:
        _render_batch_table(batches, prompt_dir, outputs_dir, project_dir)
    else:
        st.info("未找到批量提示词，请先生成AI精读提示词。")

    st.markdown("---")

    # --- Actions ---
    st.subheader("操作")

    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("生成AI精读提示词", use_container_width=True):
            _run_ai_prompt_generation(project_dir)
    with col2:
        if st.button("导入AI精读结果", use_container_width=True):
            _run_ai_import(project_dir)
    with col3:
        if st.button("验证AI输出", use_container_width=True):
            _run_validation(project_dir)


def _render_readiness_status(project_dir, ai_dir, prompt_dir, outputs_dir):
    """Show overall readiness and metrics."""
    prompt_files = find_all_files(prompt_dir, "batch_*_prompt.md")
    output_files = find_all_files(outputs_dir, "batch_*_output.json")
    valid_outputs = 0
    invalid_outputs = 0
    for f in output_files:
        data = safe_load_json(f)
        if data and "literature_cards" in data:
            valid_outputs += 1
        else:
            invalid_outputs += 1

    total_cards = 0
    for f in output_files:
        data = safe_load_json(f)
        if data and "literature_cards" in data:
            total_cards += len(data["literature_cards"])

    render_metric_row([
        {"label": "批量提示词", "value": len(prompt_files)},
        {"label": "AI输出文件", "value": len(output_files)},
        {"label": "有效JSON", "value": valid_outputs},
        {"label": "已导入卡片", "value": total_cards},
    ])

    # v0.4.5: Reading level distribution from acquisition results
    results_path = project_dir / "10_ai_reading" / "full_text_acquisition_results.xlsx"
    if results_path.exists():
        df = safe_load_excel(results_path)
        if df is not None and "ai_reading_level" in df.columns:
            levels = df["ai_reading_level"].value_counts().to_dict()
            ft = levels.get("full_text", 0)
            ao = levels.get("abstract_only", 0)
            mo = levels.get("metadata_only", 0)
            st.markdown("**阅读级别分布** (v0.4.5)")
            lc1, lc2, lc3 = st.columns(3)
            with lc1:
                st.metric("全文精读", ft, delta_color="off")
            with lc2:
                st.metric("摘要精读", ao, delta_color="off")
            with lc3:
                st.metric("元数据分析", mo, delta_color="off")
            # Color indicator
            if ft > 0:
                st.caption("🟢 = 全文可用 | 🟡 = 仅摘要 | 🔴 = 仅元数据")

    # Readiness
    if valid_outputs >= 10 and total_cards >= 50:
        st.success("**可进入正文写作** — 所有AI精读结果已就绪。")
    elif len(prompt_files) >= 10 and valid_outputs == 0:
        st.warning("**可进行人工AI精读** — 请将提示词复制到 Claude / DeepSeek，并将AI输出粘贴回系统。")
    elif valid_outputs > 0:
        st.info(f"**进行中** — {valid_outputs}/10 批次已完成AI精读。")
    else:
        st.info("**未准备好** — 请先生成AI精读提示词。")


def _collect_batch_info(prompt_dir: Path, outputs_dir: Path) -> list:
    """Collect batch status info from prompt and output files."""
    prompt_files = sorted(prompt_dir.glob("batch_*_prompt.md"))
    batches = []

    for pf in prompt_files:
        batch_id = pf.stem.replace("_prompt", "")
        batch_num = batch_id.split("_")[1] if "_" in batch_id else "?"
        output_file = outputs_dir / f"{batch_id}_output.json"

        info = {
            "batch_id": batch_id,
            "batch_num": batch_num,
            "prompt_exists": True,
            "output_exists": output_file.exists(),
            "json_valid": False,
            "card_count": 0,
            "needs_manual_check": 0,
        }

        if output_file.exists():
            data = safe_load_json(output_file)
            if data and "literature_cards" in data:
                info["json_valid"] = True
                cards = data["literature_cards"]
                info["card_count"] = len(cards)
                info["needs_manual_check"] = sum(1 for c in cards if c.get("needs_manual_check"))

        batches.append(info)

    return batches


def _render_batch_table(batches, prompt_dir, outputs_dir, project_dir):
    """Render the interactive batch status table."""
    import pandas as pd

    df = pd.DataFrame(batches)
    if "batch_num" in df.columns:
        df = df.sort_values("batch_num")

    # Display as a nice table with per-row actions
    for _, row in df.iterrows():
        bid = row["batch_id"]
        bnum = row.get("batch_num", "?")

        with st.container(border=True):
            cols = st.columns([1, 1, 1, 1, 1, 2])
            with cols[0]:
                st.markdown(f"**批次 {bnum}**")
            with cols[1]:
                status_badge("complete" if row["prompt_exists"] else "pending", "提示词")
            with cols[2]:
                if row["output_exists"]:
                    if row["json_valid"]:
                        status_badge("complete", f"{row['card_count']} 卡片")
                    else:
                        status_badge("error", "JSON无效")
                else:
                    status_badge("pending", "无输出")
            with cols[3]:
                mcheck = row.get("needs_manual_check", 0)
                if mcheck > 0:
                    status_badge("warning", f"{mcheck} 需复核")
                else:
                    st.caption("—")
            with cols[4]:
                _render_readiness_badge(row)

            with cols[5]:
                # View prompt
                prompt_file = prompt_dir / f"{bid}_prompt.md"
                if prompt_file.exists():
                    with st.popover("查看提示词"):
                        content = safe_load_md(prompt_file)
                        st.markdown(content[:5000])
                        if len(content) > 5000:
                            st.caption(f"... （共 {len(content)} 字符）")
                        copy_btn = st.button("复制提示词", key=f"copy_{bid}")
                        if copy_btn:
                            st.code(content, language=None)

                # Upload / paste output
                if not row["output_exists"]:
                    output_file = outputs_dir / f"{bid}_output.json"
                    with st.popover("粘贴AI输出"):
                        pasted = st.text_area(
                            "将AI返回的JSON结果粘贴到此处：",
                            height=300,
                            key=f"paste_{bid}",
                            placeholder='{"batch_id": "...", "literature_cards": [...]}',
                        )
                        if st.button("保存输出", key=f"save_{bid}"):
                            try:
                                data = json.loads(pasted)
                                output_file.write_text(
                                    json.dumps(data, ensure_ascii=False, indent=2),
                                    encoding="utf-8",
                                )
                                st.success(f"已保存至 {output_file.name}")
                                st.rerun()
                            except json.JSONDecodeError as e:
                                st.error(f"JSON格式无效：{e}")
                else:
                    output_file = outputs_dir / f"{bid}_output.json"
                    with st.popover("查看输出"):
                        data = safe_load_json(output_file)
                        if data:
                            st.code(
                                json.dumps(data, ensure_ascii=False, indent=2)[:3000],
                                language="json",
                            )


def _render_readiness_badge(row):
    """Show readiness for a single batch."""
    if row["output_exists"] and row["json_valid"]:
        if row["card_count"] == 5:
            if row.get("needs_manual_check", 0) == 0:
                status_badge("ready", "正常")
            else:
                status_badge("warning", "需检查")
        else:
            status_badge("error", f"{row['card_count']}/5 卡片")
    elif row["output_exists"]:
        status_badge("error", "无效")
    else:
        status_badge("pending", "等待中")


def _run_ai_prompt_generation(project_dir: Path):
    """Run AIReadingManager to generate prompts."""
    with st.status("正在生成AI精读提示词...", expanded=True) as status:
        try:
            from src.ai_reading_manager import AIReadingManager
            manager = AIReadingManager(project_dir, mode="prompt_export")
            stats = manager.run(max_records=50, batch_size=5)
            status.write(f"已生成 {stats.get('batch_count', 0)} 批次")
            status.write(f"卡片总数：{stats.get('cards_generated', 0)}")
            status.update(label="提示词已生成！", state="complete")
            st.rerun()
        except Exception as e:
            status.update(label=f"生成失败：{e}", state="error")


def _run_ai_import(project_dir: Path):
    """Run import_ai_reading_outputs.py via subprocess."""
    script = str(get_project_root() / "scripts" / "import_ai_reading_outputs.py")
    args = [script, "--project", str(project_dir)]

    with st.status("正在导入AI精读结果...", expanded=True) as status:
        process = subprocess.Popen(
            [sys.executable] + args,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            cwd=str(get_project_root()),
        )
        for line in iter(process.stdout.readline, ""):
            if line:
                status.write(line.strip())
        process.wait(timeout=300)

        if process.returncode == 0:
            status.update(label="导入完成！", state="complete")
            st.rerun()
        else:
            status.update(label="导入失败", state="error")


def _run_validation(project_dir: Path):
    """Run validate_real_ai_reading.py via subprocess."""
    script = str(get_project_root() / "scripts" / "validate_real_ai_reading.py")
    args = [script, "--project", str(project_dir), "--json"]

    with st.status("正在运行验证...", expanded=True) as status:
        process = subprocess.Popen(
            [sys.executable] + args,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=str(get_project_root()),
        )
        stdout, stderr = process.communicate(timeout=60)

        if process.returncode == 0:
            try:
                result = json.loads(stdout)
                readiness = result.get("readiness", "UNKNOWN")
                cn_readiness = READINESS_CN.get(readiness, readiness)
                if readiness == "READY_FOR_V0.5_WRITING":
                    status.update(label=cn_readiness, state="complete")
                else:
                    status.update(label=cn_readiness, state="error")
                if "stats" in result:
                    for k, v in result["stats"].items():
                        status.write(f"{k}: {v}")
            except json.JSONDecodeError:
                status.write(stdout)
        else:
            status.update(label="验证失败", state="error")
            status.write(stderr)

    # Show validation report if it exists
    report_path = project_dir / "10_ai_reading" / "summary_reports" / "v0.4.1_real_ai_reading_report.md"
    if report_path.exists():
        with st.expander("验证报告"):
            st.markdown(safe_load_md(report_path))

    # Next-step suggestion
    from ui.i18n import NEXT_STEP_SUGGESTIONS_CN
    st.markdown("---")
    st.subheader(NEXT_STEP_SUGGESTIONS_CN["title"])
    _render_workspace_next_step(project_dir)


def _render_workspace_next_step(project_dir: Path) -> None:
    """Render next-step suggestion for AI reading workspace."""
    from ui.i18n import NEXT_STEP_SUGGESTIONS_CN

    ai_dir = project_dir / "10_ai_reading"
    output_files = list((ai_dir / "ai_outputs").glob("batch_*_output.json")) if (ai_dir / "ai_outputs").exists() else []
    prompt_files = list((ai_dir / "prompt_batches").glob("batch_*_prompt.md")) if (ai_dir / "prompt_batches").exists() else []

    valid_outputs = 0
    for f in output_files:
        data = safe_load_json(f)
        if data and "literature_cards" in data:
            valid_outputs += 1

    if valid_outputs >= len(prompt_files) and valid_outputs > 0:
        st.success(f"✅ {NEXT_STEP_SUGGESTIONS_CN['ready_for_writing']}")
    elif valid_outputs > 0:
        st.info(f"🔄 {NEXT_STEP_SUGGESTIONS_CN['need_ai_reading']}（{valid_outputs}/{len(prompt_files)} 批次已导入）")
    elif prompt_files:
        st.warning(f"⚠️ {NEXT_STEP_SUGGESTIONS_CN['ai_not_imported']}")
    else:
        st.info(f"📋 {NEXT_STEP_SUGGESTIONS_CN['need_ai_reading']}")
