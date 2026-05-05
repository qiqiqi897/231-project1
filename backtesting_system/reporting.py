from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def save_nav_plot(nav: pd.Series, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 5))
    nav.plot(ax=ax)
    ax.set_title("Portfolio NAV Curve")
    ax.set_xlabel("Date")
    ax.set_ylabel("Net Asset Value")
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def save_json_log(log: dict[str, Any], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(log, indent=2))


def save_backtest_artifacts(
    nav: pd.Series,
    pnl: pd.Series,
    daily_returns: pd.Series,
    weight_history: pd.DataFrame,
    summary: pd.DataFrame,
    metadata: dict[str, Any],
    output_dir: Path,
) -> dict[str, str]:
    output_dir.mkdir(parents=True, exist_ok=True)

    nav_path = output_dir / "nav.csv"
    pnl_path = output_dir / "pnl.csv"
    returns_path = output_dir / "daily_returns.csv"
    weights_path = output_dir / "weights.csv"
    summary_path = output_dir / "summary.csv"
    nav_plot_path = output_dir / "nav_curve.png"
    log_path = output_dir / "experiment_log.json"

    nav.to_csv(nav_path, header=True)
    pnl.to_csv(pnl_path, header=True)
    daily_returns.to_csv(returns_path, header=True)
    weight_history.to_csv(weights_path, index=True)
    summary.to_csv(summary_path, index=False)
    save_nav_plot(nav, nav_plot_path)

    log = {
        "metadata": metadata,
        "outputs": {
            "nav": str(nav_path),
            "pnl": str(pnl_path),
            "daily_returns": str(returns_path),
            "weights": str(weights_path),
            "summary": str(summary_path),
            "nav_curve": str(nav_plot_path),
        },
    }
    save_json_log(log, log_path)

    return {
        "nav": str(nav_path),
        "pnl": str(pnl_path),
        "daily_returns": str(returns_path),
        "weights": str(weights_path),
        "summary": str(summary_path),
        "nav_curve": str(nav_plot_path),
        "log": str(log_path),
    }

