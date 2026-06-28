"""Colored status pills for pipeline stages and validation results."""

import streamlit as st

from ui.i18n import STATUS_CN

STATUS_COLORS = {
    "complete": "green",
    "completed": "green",
    "pass": "green",
    "passed": "green",
    "ready": "green",
    "running": "blue",
    "in_progress": "blue",
    "pending": "gray",
    "not_started": "gray",
    "error": "red",
    "failed": "red",
    "fail": "red",
    "warning": "orange",
    "needs_manual_action": "orange",
    "needs_manual_check": "orange",
    "skipped": "gray",
    "waiting": "gray",
    "invalid": "red",
}

STATUS_ICONS = {
    "complete": ":white_check_mark:",
    "completed": ":white_check_mark:",
    "pass": ":white_check_mark:",
    "passed": ":white_check_mark:",
    "ready": ":white_check_mark:",
    "running": ":arrows_counterclockwise:",
    "in_progress": ":arrows_counterclockwise:",
    "pending": ":black_square_button:",
    "not_started": ":black_square_button:",
    "error": ":x:",
    "failed": ":x:",
    "fail": ":x:",
    "warning": ":warning:",
    "needs_manual_action": ":warning:",
    "needs_manual_check": ":warning:",
    "skipped": ":heavy_minus_sign:",
    "waiting": ":black_square_button:",
    "invalid": ":x:",
}


def status_badge(status: str, label: str = None) -> None:
    """Render a colored status pill in Streamlit.

    Args:
        status: Status key (e.g., 'complete', 'error', 'pending')
        label: Optional override label. Defaults to Chinese translation of status.
    """
    status_lower = status.lower().replace(" ", "_")
    color = STATUS_COLORS.get(status_lower, "gray")
    icon = STATUS_ICONS.get(status_lower, "")

    if label is None:
        label = STATUS_CN.get(status_lower, status.replace("_", " ").title())

    st.markdown(
        f'<span style="color:{color};font-weight:600;">{icon} {label}</span>',
        unsafe_allow_html=True,
    )
