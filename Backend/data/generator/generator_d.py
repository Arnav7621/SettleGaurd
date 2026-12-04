import pandas as pd
import numpy as np

'''
Generates Section D records

Section D: Delivery and Funds Position
    D.1 demat_holding_qty           | int           | Shares the seller holds at start of day (SELL side)
    D.2 holding_coverage_ratio      | float         | demat_holding_qty / quantity; below 1 means short delivery risk (SELL side)
    D.3 shares_pledged_qty          | int           | Shares locked or pledged and not deliverable (SELL side)
    D.4 funds_available_inr         | float         | Cash available (BUY side)
    D.5 funds_coverage_ratio        | float         | funds_available_inr / notional_inr (BUY side)
'''

# ---------------------------------
# General Configurations

RANDOM_SEED = 45

MIN_HOLDING_MULTIPLIER = 0.0
MAX_HOLDING_MULTIPLIER = 1.5

MAX_PLEDGED_RATIO = 0.30

MIN_FUNDS_COVERAGE = 0.0
MAX_FUNDS_COVERAGE = 1.5

# ---------------------------------
# Generate Records

def generate_d(df: pd.DataFrame, n: int) -> pd.DataFrame:

    rng = np.random.default_rng(RANDOM_SEED)

    # data checks

    required_columns = [
        "side",
        "quantity",
        "notional_inr"
    ]

    if df[required_columns].isna().any().any():
        raise ValueError(
            "Sections B must be generated before Section D."
        )

    if (df["quantity"] <= 0).any():
        raise ValueError("Trade quantities must be positive.")

    if (df["notional_inr"] <= 0).any():
        raise ValueError("Notional values must be positive.")

    if not df["side"].isin(["BUY", "SELL"]).all():
        raise ValueError("Invalid trade side detected.")

    # Separate BUY and SELL records
    sell_mask = df["side"] == "SELL"
    buy_mask = df["side"] == "BUY"

    # Initialize Section D columns for numerical calculation 
    df["demat_holding_qty"] = 0
    df["holding_coverage_ratio"] = 0.0
    df["shares_pledged_qty"] = 0
    df["funds_available_inr"] = 0.0
    df["funds_coverage_ratio"] = 0.0

    # D1. Demat Holding Quantity (SELL side)
    sell_count = sell_mask.sum()

    holding_multipliers = rng.uniform(
        MIN_HOLDING_MULTIPLIER,
        MAX_HOLDING_MULTIPLIER,
        size=sell_count
    )

    df.loc[sell_mask, "demat_holding_qty"] = np.floor(
        df.loc[sell_mask, "quantity"].to_numpy()
        * holding_multipliers
    ).astype(int)

    # D2. Holding Coverage Ratio (SELL side)
    df.loc[sell_mask, "holding_coverage_ratio"] = (
        df.loc[sell_mask, "demat_holding_qty"] / df.loc[sell_mask, "quantity"]
    )

    # D3. Shares Pledged Quantity (SELL side)
    pledged_ratios = rng.uniform(
        0,
        MAX_PLEDGED_RATIO,
        size=sell_count
    )

    df.loc[sell_mask, "shares_pledged_qty"] = np.floor(
        df.loc[sell_mask, "demat_holding_qty"].to_numpy()
        * pledged_ratios
    ).astype(int)

    # D4. Funds Available (BUY side)
    buy_count = buy_mask.sum()

    funds_coverage = rng.uniform(
        MIN_FUNDS_COVERAGE,
        MAX_FUNDS_COVERAGE,
        size=buy_count
    )

    df.loc[buy_mask, "funds_available_inr"] = (
        df.loc[buy_mask, "notional_inr"].to_numpy()
        * funds_coverage
    ).round(2)

    # D5. Funds Coverage Ratio (BUY side)
    df.loc[buy_mask, "funds_coverage_ratio"] = (
        df.loc[buy_mask, "funds_available_inr"]
        / df.loc[buy_mask, "notional_inr"]
    )

    return df