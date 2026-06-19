"""Transparent rule-based bot scoring."""

from __future__ import annotations

import pandas as pd

from .utils import DATA_DIR

# Broad engagement-based IVT rules calibrated to the CNET/Cloudflare benchmark:
# roughly 57.4% automated traffic versus 42.6% human traffic.
BOT_RULES = [
    (
        "R1_short_session",
        lambda d: d["session_duration_min"] < 2.0,
        1,
    ),
    (
        "R2_low_page_depth",
        lambda d: d["page_views"] <= 4,
        1,
    ),
    (
        "R3_elevated_bounce",
        lambda d: d["bounce_rate"] > 0.255,
        1,
    ),
    (
        "R4_high_risk_source",
        lambda d: d["traffic_source"].isin(["Direct", "Referral"]),
        1,
    ),
    (
        "R5_low_return_frequency",
        lambda d: d["previous_visits"] <= 1,
        1,
    ),
    (
        "R6_shallow_time_on_page",
        lambda d: d["time_on_page_min"] < 4.0,
        1,
    ),
]

BOT_THRESHOLD = 3


def score_sessions(df: pd.DataFrame, bot_threshold: int = BOT_THRESHOLD) -> pd.DataFrame:
    out = df.copy()
    out["bot_score"] = 0

    for rule_name, condition, points in BOT_RULES:
        mask = condition(out)
        out.loc[mask, "bot_score"] += points
        out[f"flag_{rule_name}"] = mask.astype(int)

    out["bot_flag"] = (out["bot_score"] >= bot_threshold).astype(int)
    out["traffic_segment_primary"] = out["bot_flag"].map(
        {0: "likely_human", 1: "likely_bot"}
    )

    max_score = max(int(out["bot_score"].max()), bot_threshold)
    out["traffic_segment"] = pd.cut(
        out["bot_score"],
        bins=[-1, bot_threshold - 1, bot_threshold, max_score + 1],
        labels=["likely_human", "suspected_bot", "likely_bot"],
        ordered=False,
    )

    return out


def bot_summary_by_source(df: pd.DataFrame) -> pd.DataFrame:
    grp = (
        df.groupby("traffic_source")
        .agg(
            sessions=("session_id", "count"),
            bot_sessions=("bot_flag", "sum"),
            avg_bot_score=("bot_score", "mean"),
            avg_page_views=("page_views", "mean"),
            avg_session_duration=("session_duration_min", "mean"),
            conversion_rate=("conversion_flag", "mean"),
        )
        .reset_index()
    )

    grp["bot_share_pct"] = (grp["bot_sessions"] / grp["sessions"] * 100).round(1)
    grp["conversion_rate_pct"] = (grp["conversion_rate"] * 100).round(2)
    return grp.sort_values("bot_share_pct", ascending=False)


def save_bot_scored(df: pd.DataFrame) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(DATA_DIR / "bot_scored_sessions.csv", index=False)
