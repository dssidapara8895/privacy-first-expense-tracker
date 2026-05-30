import pandas as pd


def estimate_next_month_spending(df: pd.DataFrame) -> float:
    if df.empty:
        return 0.0

    if "month" not in df.columns:
        return float(df["amount"].sum())

    monthly_totals = df.groupby("month")["amount"].sum()

    if monthly_totals.empty:
        return 0.0

    return float(monthly_totals.mean())
