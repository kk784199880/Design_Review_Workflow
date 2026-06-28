"""Render rows of st.metric cards for summary statistics."""

import streamlit as st
from typing import Dict, List


def render_metric_row(metrics: List[Dict[str, str]], columns: int = 4) -> None:
    """Render a row of st.metric cards.

    Args:
        metrics: List of dicts with 'label', 'value', and optional 'delta'.
                 Example: [{'label': 'Total Records', 'value': '127', 'delta': '+12'}]
        columns: Number of columns in the row.
    """
    cols = st.columns(columns)
    for i, metric in enumerate(metrics):
        col_idx = i % columns
        with cols[col_idx]:
            delta = metric.get("delta")
            st.metric(
                label=metric["label"],
                value=metric["value"],
                delta=delta,
            )
