from __future__ import annotations

import pandas as pd


def load_close_price_matrix(csv_path: str) -> pd.DataFrame:
    """Load CSV and return close prices indexed by date and ticker columns."""
    df = pd.read_csv(csv_path)
    required_cols = {"ticker", "date", "close"}
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {sorted(missing)}")

    df["date"] = pd.to_datetime(df["date"])
    close = (
        df.pivot(index="date", columns="ticker", values="close")
        .sort_index()
        .sort_index(axis=1)
    )

    if close.isna().any().any():
        close = close.ffill().dropna(how="any")

    if close.empty:
        raise ValueError("No usable close-price data after preprocessing.")
    return close

