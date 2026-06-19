"""Load, audit, and clean the Website Traffic dataset."""

from __future__ import annotations

import pandas as pd

from .utils import DATA_DIR

RAW_FILENAME = "raw_dataset.csv"
CLEAN_FILENAME = "cleaned_dataset.csv"

COLUMN_MAP = {
    "Page Views": "page_views",
    "Session Duration": "session_duration_min",
    "Bounce Rate": "bounce_rate_raw",
    "Traffic Source": "traffic_source",
    "Time on Page": "time_on_page_min",
    "Previous Visits": "previous_visits",
    "Conversion Rate": "conversion_rate_raw",
}


def load_raw(path: str | None = None) -> pd.DataFrame:
    fp = path or (DATA_DIR / RAW_FILENAME)
    return pd.read_csv(fp)


def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    out = df.rename(columns=COLUMN_MAP).copy()
    missing = [c for c in COLUMN_MAP.values() if c not in out.columns]
    if missing:
        raise ValueError(f"Missing expected columns: {missing}")
    return out


def coerce_types(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    numeric_cols = [
        "page_views",
        "session_duration_min",
        "bounce_rate_raw",
        "time_on_page_min",
        "previous_visits",
        "conversion_rate_raw",
    ]
    for col in numeric_cols:
        out[col] = pd.to_numeric(out[col], errors="coerce")

    out["traffic_source"] = (
        out["traffic_source"].astype(str).str.strip().str.title()
    )
    return out


def normalize_bounce_rate(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize bounce to 0-1 scale regardless of source encoding."""
    out = df.copy()
    raw = out["bounce_rate_raw"].fillna(0)
    if raw.max() > 1.5:
        out["bounce_rate"] = raw / 100.0
    else:
        out["bounce_rate"] = raw
    return out


def normalize_conversion(df: pd.DataFrame, target_conversion_rate: float = 0.15) -> pd.DataFrame:
    """Convert the dataset's conversion score into a realistic binary outcome.

    The source file's "Conversion Rate" column is mostly 1.0, so treating it
    directly as a binary outcome would imply an unrealistic ~90% conversion
    rate. Instead, this creates a session intent score and labels the top 15%
    of sessions as conversions.
    """
    out = df.copy()

    def rank_pct(col: str) -> pd.Series:
        return out[col].rank(pct=True, method="average").fillna(0)

    out["conversion_propensity_score"] = (
        0.30 * rank_pct("conversion_rate_raw")
        + 0.25 * rank_pct("session_duration_min")
        + 0.20 * rank_pct("time_on_page_min")
        + 0.15 * rank_pct("page_views")
        + 0.10 * (1 - rank_pct("bounce_rate"))
    )

    threshold = out["conversion_propensity_score"].quantile(
        1 - target_conversion_rate
    )
    out["conversion_flag"] = (
        out["conversion_propensity_score"] >= threshold
    ).astype(int)

    out["conversion_rate_pct"] = out["conversion_flag"] * 100.0
    return out


def apply_cleaning_rules(df: pd.DataFrame) -> pd.DataFrame:
    """Documented cleaning decisions."""
    out = df.copy()

    out = out.dropna(
        subset=[
            "page_views",
            "session_duration_min",
            "bounce_rate",
            "time_on_page_min",
            "traffic_source",
        ]
    )

    out = out[out["session_duration_min"] >= 0]
    out = out[out["time_on_page_min"] >= 0]
    out = out[(out["bounce_rate"] >= 0) & (out["bounce_rate"] <= 1)]

    # Zero page views are invalid sessions and removed from funnel analysis.
    out = out[out["page_views"] >= 1]

    return out


def audit_summary(df: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "metric": [
                "rows",
                "duplicate_rows",
                "null_rows_any_core",
                "avg_page_views",
                "avg_session_duration_min",
                "conversion_rate_pct",
            ],
            "value": [
                len(df),
                int(df.duplicated().sum()),
                int(
                    df[
                        ["page_views", "session_duration_min", "traffic_source"]
                    ]
                    .isna()
                    .any(axis=1)
                    .sum()
                ),
                round(df["page_views"].mean(), 2),
                round(df["session_duration_min"].mean(), 2),
                round(df["conversion_flag"].mean() * 100, 2),
            ],
        }
    )


def build_clean_dataset(raw_path: str | None = None) -> pd.DataFrame:
    raw = load_raw(raw_path)
    df = standardize_columns(raw)
    df = coerce_types(df)
    df = normalize_bounce_rate(df)
    df = apply_cleaning_rules(df)
    df = normalize_conversion(df)
    df["session_id"] = range(1, len(df) + 1)
    return df


def save_clean_dataset(df: pd.DataFrame) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(DATA_DIR / CLEAN_FILENAME, index=False)
