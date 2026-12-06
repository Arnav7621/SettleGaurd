import pandas as pd
import numpy as np

'''
Generates Section G records

Section G: Outcomes
    G.1 failed                  | int (0/1)         | Target. Did the trade fail to settle on time
    G.2 fail_reason             | category          | SHORT_DELIVERY, FUNDS_SHORTFALL, LATE_CONFIRMATION, DETAIL_MISMATCH, NONE
    G.3 auction_price_diff_inr  | float             | Price difference paid if sent to auction
    G.4 penalty_inr             | float             | Penalty charged
    G.5 funding_cost_inr        | float             | Cost of delay
    G.6 total_fail_cost_inr     | float             | Sum of the above (ground truth for the simulation)
    G.7 fix_type                | category          | ARRANGE_SHARES, ARRANGE_FUNDS, CHASE_CUSTODIAN, CORRECT_DETAILS
    G.8 fix_time_min            | float             | Ops minutes needed to fix this trade
'''

# ---------------------------------
# General Configurations

RANDOM_SEED = 49

# Base probability of a failure unrelated to the explicitly modelled risk conditions.
BASE_FAILURE_PROBABILITY = 0.005

# Additional failure probabilities
SHORT_DELIVERY_RISK = 0.35
FUNDS_SHORTFALL_RISK = 0.35
LATE_CONFIRMATION_RISK = 0.20
DETAIL_MISMATCH_RISK = 0.005

MAX_FAILURE_PROBABILITY = 0.95

# Cost assumptions
MIN_AUCTION_DIFF_RATE = 0.005
MAX_AUCTION_DIFF_RATE = 0.03

PENALTY_RATE = 0.0005

ANNUAL_FUNDING_RATE = 0.12
MIN_DELAY_DAYS = 1
MAX_DELAY_DAYS = 3

# Operational resolution time ranges (minutes)
FIX_TIME_RANGES = {
    "ARRANGE_SHARES": (30, 240),
    "ARRANGE_FUNDS": (15, 180),
    "CHASE_CUSTODIAN": (10, 120),
    "CORRECT_DETAILS": (15, 90)
}

# ---------------------------------
# Generate Records

def generate_g(df, n):

    rng = np.random.default_rng(RANDOM_SEED)

    # data check
    required_columns = [
        "side",
        "quantity",
        "notional_inr",
        "demat_holding_qty",
        "shares_pledged_qty",
        "holding_coverage_ratio",
        "funds_coverage_ratio",
        "requires_custodian_confirmation",
        "is_confirmed",
        "minutes_to_cutoff"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if df[required_columns].isna().any().any():
        raise ValueError(
            "Required input fields contain missing values."
        )

    # potential failure conditions

    sell_mask = df["side"].eq("SELL").to_numpy()
    buy_mask = df["side"].eq("BUY").to_numpy()

    # Shares available after accounting for pledged shares.
    deliverable_shares = (
        df["demat_holding_qty"]
        - df["shares_pledged_qty"]
    )

    effective_holding_coverage = (
        deliverable_shares / df["quantity"]
    )

    short_delivery_mask = (
        sell_mask
        & (effective_holding_coverage < 1)
    )

    funds_shortfall_mask = (
        buy_mask
        & (df["funds_coverage_ratio"].to_numpy() < 1)
    )

    late_confirmation_mask = (
        df["requires_custodian_confirmation"].to_numpy(dtype=bool)
        & ~df["is_confirmed"].to_numpy(dtype=bool)
    )

    # Detail mismatch is simulated independently.
    detail_mismatch_scores = np.full(
        n,
        DETAIL_MISMATCH_RISK
    )

    # Failure Probability

    short_delivery_scores = (
        short_delivery_mask * SHORT_DELIVERY_RISK
    )

    funds_shortfall_scores = (
        funds_shortfall_mask * FUNDS_SHORTFALL_RISK
    )

    late_confirmation_scores = (
        late_confirmation_mask * LATE_CONFIRMATION_RISK
    )

    failure_probabilities = (
        BASE_FAILURE_PROBABILITY
        + short_delivery_scores
        + funds_shortfall_scores
        + late_confirmation_scores
        + detail_mismatch_scores
    )

    failure_probabilities = np.minimum(
        failure_probabilities,
        MAX_FAILURE_PROBABILITY
    )

    failed = (
        rng.random(n) < failure_probabilities
    )

    # G1. failed
    df["failed"] = failed.astype(int)

    # G3. Failure reason

    failure_reasons = np.full(
        n,
        "NONE",
        dtype=object
    )

    reason_scores = np.column_stack([
        short_delivery_scores,
        funds_shortfall_scores,
        late_confirmation_scores,
        detail_mismatch_scores
    ])

    reason_names = [
        "SHORT_DELIVERY",
        "FUNDS_SHORTFALL",
        "LATE_CONFIRMATION",
        "DETAIL_MISMATCH"
    ]

    failed_indices = np.flatnonzero(failed)

    for index in failed_indices:

        scores = reason_scores[index]

        probabilities = scores / scores.sum()

        failure_reasons[index] = rng.choice(
            reason_names,
            p=probabilities
        )

    # G2. reason of failure
    df["fail_reason"] = failure_reasons


    # initialize Financial Outcomes
    df["auction_price_diff_inr"] = 0.0
    df["penalty_inr"] = 0.0
    df["funding_cost_inr"] = 0.0

    # G3. Auction Price Difference

    auction_mask = df["fail_reason"].eq("SHORT_DELIVERY")

    auction_rates = rng.uniform(
        MIN_AUCTION_DIFF_RATE,
        MAX_AUCTION_DIFF_RATE,
        size=n
    )

    df.loc[auction_mask, "auction_price_diff_inr"] = (
        df.loc[auction_mask, "notional_inr"]
        * auction_rates[auction_mask.to_numpy()]
    ).round(2)

    # G4. Penalty

    df.loc[failed, "penalty_inr"] = (
        df.loc[failed, "notional_inr"]
        * PENALTY_RATE
    ).round(2)

    # G5. Funding Cost

    delay_days = rng.integers(
        MIN_DELAY_DAYS,
        MAX_DELAY_DAYS + 1,
        size=n
    )

    df.loc[failed, "funding_cost_inr"] = (
        df.loc[failed, "notional_inr"]
        * ANNUAL_FUNDING_RATE
        * delay_days[failed]
        / 365
    ).round(2)

    # G6. Total Failure Cost

    df["total_fail_cost_inr"] = (
        df["auction_price_diff_inr"]
        + df["penalty_inr"]
        + df["funding_cost_inr"]
    ).round(2)

    # G7. Fix Type

    fix_type_mapping = {
        "SHORT_DELIVERY": "ARRANGE_SHARES",
        "FUNDS_SHORTFALL": "ARRANGE_FUNDS",
        "LATE_CONFIRMATION": "CHASE_CUSTODIAN",
        "DETAIL_MISMATCH": "CORRECT_DETAILS"
    }

    df["fix_type"] = (
        df["fail_reason"].map(fix_type_mapping)
    )

    # G8. Fix Time

    df["fix_time_min"] = 0.0

    for fix_type, (min_time, max_time) in FIX_TIME_RANGES.items():

        fix_mask = df["fix_type"].eq(fix_type)

        df.loc[fix_mask, "fix_time_min"] = rng.integers(
            min_time,
            max_time + 1,
            size=fix_mask.sum()
        )

    return df