"""Session-based engagement funnel before and after bot filtering."""

from __future__ import annotations

import pandas as pd

from .utils import DATA_DIR, OUTPUT_TABLES

FUNNEL_STAGES = [
    ("stage_1_session", lambda d: d["session_id"].notna()),
    (
        "stage_2_engaged_visit",
        lambda d: (d["page_views"] > 1) | (d["bounce_rate"] < 0.45),
    ),
    (
        "stage_3_qualified_interest",
        lambda d: (
            ((d["page_views"] > 1) | (d["bounce_rate"] < 0.45))
            & (d["session_duration_min"] >= 1.0)
            & (d["time_on_page_min"] >= 0.5)
        ),
    ),
    (
        "stage_4_conversion",
        lambda d: (d["conversion_flag"] == 1)
        & (
            ((d["page_views"] > 1) | (d["bounce_rate"] < 0.45))
            & (d["session_duration_min"] >= 1.0)
            & (d["time_on_page_min"] >= 0.5)
        ),
    ),
]

STAGE_LABELS = {
    "stage_1_session": "Session",
    "stage_2_engaged_visit": "Engaged Visit",
    "stage_3_qualified_interest": "Qualified Interest",
    "stage_4_conversion": "Conversion",
}


def compute_funnel(df: pd.DataFrame, label: str) -> pd.DataFrame:
    rows = []
    base_n = len(df)

    for stage_key, condition in FUNNEL_STAGES:
        n = int(condition(df).sum())
        rows.append(
            {
                "funnel_cohort": label,
                "stage_key": stage_key,
                "stage_name": STAGE_LABELS[stage_key],
                "sessions": n,
                "pct_of_top": round(n / base_n * 100, 2) if base_n else 0,
            }
        )

    out = pd.DataFrame(rows)
    out["step_conversion_pct"] = (
        out["sessions"] / out["sessions"].shift(1) * 100
    ).round(2)
    out.loc[out.index[0], "step_conversion_pct"] = 100.0

    out["drop_off_pct"] = (100 - out["step_conversion_pct"]).round(2)
    out.loc[out.index[0], "drop_off_pct"] = 0.0

    return out


def build_funnel_comparison(df: pd.DataFrame) -> pd.DataFrame:
    frames = [
        compute_funnel(df, "all_traffic"),
        compute_funnel(df[df["bot_flag"] == 0], "human_only"),
        compute_funnel(df[df["bot_flag"] == 1], "bot_only"),
    ]
    return pd.concat(frames, ignore_index=True)


def worst_dropoff_stage(funnel_df: pd.DataFrame, cohort: str) -> str:
    subset = funnel_df[funnel_df["funnel_cohort"] == cohort].copy()
    subset = subset[subset["stage_key"] != "stage_1_session"]
    if subset.empty:
        return "N/A"
    idx = subset["drop_off_pct"].idxmax()
    return str(subset.loc[idx, "stage_name"])


def save_funnel_summary(funnel_df: pd.DataFrame) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_TABLES.mkdir(parents=True, exist_ok=True)
    funnel_df.to_csv(DATA_DIR / "funnel_summary.csv", index=False)
    funnel_df.to_csv(OUTPUT_TABLES / "funnel_summary.csv", index=False)
