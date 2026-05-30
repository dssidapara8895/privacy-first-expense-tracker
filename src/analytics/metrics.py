import pandas as pd


def calculate_total_spending(df: pd.DataFrame) -> float:
    return float(df["amount"].sum())


def spending_by_category(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("category", as_index=False)["amount"]
        .sum()
        .sort_values("amount", ascending=False)
    )


def top_merchants(df: pd.DataFrame, limit: int = 5) -> pd.DataFrame:
    return (
        df.groupby("merchant", as_index=False)["amount"]
        .sum()
        .sort_values("amount", ascending=False)
        .head(limit)
    )
