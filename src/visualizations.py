"""Generate portfolio charts from scored session data."""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from .utils import OUTPUT_CHARTS, PALETTE, ensure_dirs, save_fig, set_plot_style


def plot_funnel_comparison(funnel_df: pd.DataFrame) -> None:
    set_plot_style()
    plot_df = funnel_df[funnel_df["funnel_cohort"].isin(["all_traffic", "human_only"])]

    fig, ax = plt.subplots(figsize=(10, 6))
    for cohort, color in [
        ("all_traffic", PALETTE["all"]),
        ("human_only", PALETTE["human"]),
    ]:
        sub = plot_df[plot_df["funnel_cohort"] == cohort]
        label = (
            "All Traffic (Raw)"
            if cohort == "all_traffic"
            else "Human-Only (Bot-Filtered)"
        )
        ax.plot(
            sub["stage_name"],
            sub["sessions"],
            marker="o",
            linewidth=2.5,
            label=label,
            color=color,
        )

    ax.set_title("Engagement Funnel: Raw Traffic vs Bot-Filtered")
    ax.set_ylabel("Sessions")
    ax.set_xlabel("Funnel Stage")
    ax.legend()
    plt.xticks(rotation=15)
    save_fig("funnel_raw_vs_human.png")


def plot_bot_share_by_source(bot_source_df: pd.DataFrame) -> None:
    set_plot_style()
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(
        data=bot_source_df.sort_values("bot_share_pct", ascending=False),
        x="traffic_source",
        y="bot_share_pct",
        color=PALETTE["bot"],
        ax=ax,
    )
    ax.set_title("Likely Bot Share by Traffic Source")
    ax.set_xlabel("Traffic Source")
    ax.set_ylabel("Bot Share (%)")
    save_fig("bot_share_by_source.png")


def plot_engagement_comparison(df: pd.DataFrame) -> None:
    set_plot_style()
    agg = (
        df.groupby("traffic_segment_primary")
        .agg(
            avg_duration=("session_duration_min", "mean"),
            avg_pages=("page_views", "mean"),
            conversion_rate=("conversion_flag", "mean"),
        )
        .reset_index()
    )

    fig, axes = plt.subplots(1, 3, figsize=(14, 5))
    metrics = [
        ("avg_duration", "Avg Session Duration (min)"),
        ("avg_pages", "Avg Page Views"),
        ("conversion_rate", "Conversion Rate"),
    ]
    colors = [PALETTE["human"], PALETTE["bot"]]

    for ax, (col, title) in zip(axes, metrics):
        sns.barplot(
            data=agg,
            x="traffic_segment_primary",
            y=col,
            hue="traffic_segment_primary",
            ax=ax,
            palette=colors,
            legend=False,
        )
        ax.set_title(title)
        ax.set_xlabel("")

    fig.suptitle("Bot vs Human Engagement Profile", y=1.02)
    save_fig("bot_vs_human_engagement.png")


def save_summary_tables(
    audit_df: pd.DataFrame,
    bot_source_df: pd.DataFrame,
    funnel_df: pd.DataFrame,
) -> None:
    ensure_dirs()
    audit_df.to_csv(OUTPUT_CHARTS.parent / "tables" / "audit_summary.csv", index=False)
    bot_source_df.to_csv(
        OUTPUT_CHARTS.parent / "tables" / "bot_summary_by_source.csv",
        index=False,
    )
    funnel_df.to_csv(OUTPUT_CHARTS.parent / "tables" / "funnel_summary.csv", index=False)
