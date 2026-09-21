"""Matplotlib figures used by the Streamlit application."""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from src.config import RISK_ORDER


PALETTE = {"Low": "#2E7D32", "Moderate": "#ED6C02", "High": "#C62828"}


def risk_distribution_figure(frame: pd.DataFrame):
    counts = frame["Diabetes_Risk"].value_counts().reindex(RISK_ORDER, fill_value=0)
    fig, axis = plt.subplots(figsize=(7.2, 4.0))
    axis.bar(counts.index, counts.values, color=[PALETTE[item] for item in counts.index])
    axis.set_title("Diabetes risk distribution")
    axis.set_xlabel("Risk category")
    axis.set_ylabel("Patient records")
    axis.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return fig


def numeric_by_risk_figure(frame: pd.DataFrame, column: str, label: str):
    fig, axis = plt.subplots(figsize=(7.2, 4.0))
    sns.boxplot(
        data=frame,
        x="Diabetes_Risk",
        y=column,
        order=RISK_ORDER,
        palette=PALETTE,
        hue="Diabetes_Risk",
        legend=False,
        ax=axis,
    )
    axis.set_title(f"{label} by diabetes risk")
    axis.set_xlabel("Risk category")
    axis.set_ylabel(label)
    axis.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return fig


def confusion_matrix_figure(matrix: pd.DataFrame):
    fig, axis = plt.subplots(figsize=(6.2, 4.8))
    sns.heatmap(matrix, annot=True, fmt="d", cmap="Blues", cbar=False, ax=axis)
    axis.set_title("Holdout confusion matrix")
    axis.set_xlabel("Predicted class")
    axis.set_ylabel("Actual class")
    fig.tight_layout()
    return fig
