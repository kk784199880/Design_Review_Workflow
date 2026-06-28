"""Page 9: 系统设置 — view and edit .env configuration."""

import os
from pathlib import Path

import streamlit as st

from src.utils import get_project_root
from ui.ui_utils import check_api_keys, get_env_value
from ui.i18n import DISPLAY_MODE_CN
from ui.components.status_badge import status_badge


def settings_page():
    """Settings page: API key status, .env viewer, pipeline defaults, display mode."""
    st.title("系统设置")
    st.caption("管理API密钥与流程配置 — v0.4.7")

    # Initialize display mode in session state
    if "display_mode" not in st.session_state:
        st.session_state["display_mode"] = "user"

    root = get_project_root()
    env_path = root / ".env"

    # --- Section 1: API Keys ---
    st.subheader("API密钥状态")

    keys = check_api_keys()
    api_names = {
        "CLAUDE_API_KEY": "Claude API（Anthropic AI助手）",
        "DEEPSEEK_API_KEY": "DeepSeek API（深度求索AI助手）",
        "OPENAI_API_KEY": "OpenAI API",
        "SEMANTIC_SCHOLAR_API_KEY": "Semantic Scholar API（语义学术检索）",
        "UNPAYWALL_EMAIL": "Unpaywall Email（开放获取查询）",
    }

    for key, configured in keys.items():
        label = api_names.get(key, key)
        cols = st.columns([2, 1])
        with cols[0]:
            st.markdown(f"**{label}**")
        with cols[1]:
            if configured:
                status_badge("complete", "已配置")
            else:
                status_badge("pending", "未配置")

    # --- Section 2: Display Mode ---
    st.subheader(DISPLAY_MODE_CN["title"])

    display_mode = st.radio(
        "选择显示模式",
        options=["user", "developer"],
        index=0 if st.session_state.get("display_mode", "user") == "user" else 1,
        format_func=lambda x: DISPLAY_MODE_CN.get(f"{x}_mode", x),
        help=f"**{DISPLAY_MODE_CN['user_mode']}**：{DISPLAY_MODE_CN['user_mode_desc']}\n\n**{DISPLAY_MODE_CN['developer_mode']}**：{DISPLAY_MODE_CN['developer_mode_desc']}",
    )
    st.session_state["display_mode"] = display_mode

    if display_mode == "user":
        st.info(f"💡 {DISPLAY_MODE_CN['user_mode_desc']}")
    else:
        st.info(f"🔧 {DISPLAY_MODE_CN['developer_mode_desc']}")

    # --- Section 3: Current .env ---
    st.subheader("环境配置文件")
    if env_path.exists():
        with st.expander(f".env（{len(env_path.read_text(encoding='utf-8').splitlines())} 行）", expanded=False):
            env_content = env_path.read_text(encoding="utf-8")
            masked = _mask_secrets(env_content)
            st.code(masked, language="bash")
    else:
        st.warning("未找到 .env 文件。请将 .env.example 复制为 .env 并填写您的API密钥。")
        example_path = root / ".env.example"
        if example_path.exists():
            with st.expander("查看 .env.example"):
                st.code(example_path.read_text(encoding="utf-8"), language="bash")

    # --- Section 4: Pipeline Defaults ---
    st.subheader("流程默认参数")

    default_max = get_env_value("MAX_RESULTS_PER_SOURCE", "100")
    default_batch = get_env_value("AI_BATCH_SIZE", "5")
    default_provider = get_env_value("AI_PROVIDER", "claude")
    default_lang = get_env_value("DEFAULT_LANGUAGE", "English")
    log_level = get_env_value("LOG_LEVEL", "INFO")

    col1, col2 = st.columns(2)
    with col1:
        st.metric("每库最大检索数", default_max)
        st.metric("AI批处理大小", default_batch)
        st.metric("AI服务提供商", default_provider)

    with col2:
        st.metric("默认语言", default_lang)
        st.metric("日志级别", log_level)
        st.metric("项目根目录", str(root))

    # --- Section 5: Quick Edit ---
    st.subheader("快速设置修改")

    st.markdown("修改以下参数后点击 **保存设置** 写入 `.env` 文件。")

    new_max = st.text_input("MAX_RESULTS_PER_SOURCE（每库最大检索数）", value=default_max)
    new_batch = st.text_input("AI_BATCH_SIZE（AI批处理大小）", value=default_batch)
    new_provider = st.selectbox(
        "AI_PROVIDER（AI服务提供商）",
        options=["claude", "deepseek", "openai"],
        index=["claude", "deepseek", "openai"].index(default_provider) if default_provider in ["claude", "deepseek", "openai"] else 0,
    )
    new_log = st.selectbox(
        "LOG_LEVEL（日志级别）",
        options=["DEBUG", "INFO", "WARNING", "ERROR"],
        index=["DEBUG", "INFO", "WARNING", "ERROR"].index(log_level) if log_level in ["DEBUG", "INFO", "WARNING", "ERROR"] else 1,
    )

    if st.button("保存设置", type="primary"):
        _write_env_setting(env_path, "MAX_RESULTS_PER_SOURCE", new_max)
        _write_env_setting(env_path, "AI_BATCH_SIZE", new_batch)
        _write_env_setting(env_path, "AI_PROVIDER", new_provider)
        _write_env_setting(env_path, "LOG_LEVEL", new_log)
        st.success("设置已保存，重启应用后生效。")


def _mask_secrets(text: str) -> str:
    """Mask API key values in displayed .env content."""
    import re
    for key in ["CLAUDE_API_KEY", "DEEPSEEK_API_KEY", "OPENAI_API_KEY", "SEMANTIC_SCHOLAR_API_KEY"]:
        pattern = rf'({key}\s*=\s*)(.+)'
        text = re.sub(pattern, r'\1***已隐藏***', text)
    return text


def _write_env_setting(env_path: Path, key: str, value: str) -> None:
    """Write or update a single key in .env file."""
    if env_path.exists():
        lines = env_path.read_text(encoding="utf-8").splitlines()
    else:
        lines = []

    found = False
    for i, line in enumerate(lines):
        if line.strip().startswith(f"{key}=") or line.strip().startswith(f"# {key}="):
            lines[i] = f"{key}={value}"
            found = True
            break

    if not found:
        lines.append(f"{key}={value}")

    env_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
