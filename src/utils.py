"""Shared utilities for paths, I/O, and plotting."""

from pathlib import Path

import matplotlib.pyplot as plt
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_CHARTS = PROJECT_ROOT / "outputs" / "charts"
OUTPUT_TABLES = PROJECT_ROOT / "outputs" / "tables"

PALETTE = {"human": "#2E86AB", "bot": "#E94F37", "all": "#6C757D"}


def ensure_dirs() -> None:
    for path in [DATA_DIR, OUTPUT_CHARTS, OUTPUT_TABLES]:
        path.mkdir(parents=True, exist_ok=True)


def set_plot_style() -> None:
    sns.set_theme(style="whitegrid", context="talk")
    plt.rcParams.update(
        {
            "figure.figsize": (10, 6),
            "axes.titlesize": 16,
            "axes.labelsize": 12,
            "legend.fontsize": 11,
        }
    )


def save_fig(filename: str) -> Path:
    ensure_dirs()
    out = OUTPUT_CHARTS / filename
    plt.tight_layout()
    plt.savefig(out, dpi=150, bbox_inches="tight")
    plt.close()
    return out
