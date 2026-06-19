"""Run the full analysis pipeline and generate outputs."""

from __future__ import annotations

import json
from pathlib import Path

from src.bot_detection import BOT_THRESHOLD, bot_summary_by_source, save_bot_scored, score_sessions
from src.data_prep import audit_summary, build_clean_dataset, save_clean_dataset
from src.funnel_analysis import build_funnel_comparison, save_funnel_summary, worst_dropoff_stage
from src.utils import OUTPUT_TABLES, ensure_dirs
from src.visualizations import (
    plot_bot_share_by_source,
    plot_engagement_comparison,
    plot_funnel_comparison,
    save_summary_tables,
)


def run_pipeline(bot_threshold: int = BOT_THRESHOLD) -> dict:
    ensure_dirs()

    clean = build_clean_dataset()
    save_clean_dataset(clean)

    scored = score_sessions(clean, bot_threshold=bot_threshold)
    save_bot_scored(scored)

    bot_source = bot_summary_by_source(scored)
    funnel = build_funnel_comparison(scored)
    save_funnel_summary(funnel)

    audit = audit_summary(clean)
    save_summary_tables(audit, bot_source, funnel)

    plot_funnel_comparison(funnel)
    plot_bot_share_by_source(bot_source)
    plot_engagement_comparison(scored)

    total_sessions = len(scored)
    bot_sessions = int(scored["bot_flag"].sum())
    human_sessions = total_sessions - bot_sessions

    all_conv = scored["conversion_flag"].mean() * 100
    human_conv = scored.loc[scored["bot_flag"] == 0, "conversion_flag"].mean() * 100
    bot_conv = scored.loc[scored["bot_flag"] == 1, "conversion_flag"].mean() * 100

    direct_row = bot_source[bot_source["traffic_source"] == "Direct"]
    direct_bot_share = (
        float(direct_row["bot_share_pct"].iloc[0]) if not direct_row.empty else 0.0
    )

    findings = {
        "total_sessions": total_sessions,
        "bot_sessions": bot_sessions,
        "human_sessions": human_sessions,
        "bot_share_pct": round(bot_sessions / total_sessions * 100, 1),
        "all_traffic_conversion_pct": round(all_conv, 2),
        "human_only_conversion_pct": round(human_conv, 2),
        "bot_only_conversion_pct": round(bot_conv, 2),
        "conversion_gap_pp": round(human_conv - all_conv, 2),
        "direct_bot_share_pct": direct_bot_share,
        "worst_dropoff_all": worst_dropoff_stage(funnel, "all_traffic"),
        "worst_dropoff_human": worst_dropoff_stage(funnel, "human_only"),
        "bot_threshold": bot_threshold,
    }

    OUTPUT_TABLES.mkdir(parents=True, exist_ok=True)
    Path(OUTPUT_TABLES / "findings.json").write_text(
        json.dumps(findings, indent=2), encoding="utf-8"
    )

    return findings


if __name__ == "__main__":
    results = run_pipeline()
    print(json.dumps(results, indent=2))
