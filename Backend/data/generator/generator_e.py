import pandas as pd
import numpy as np

'''
Generates Section E records

Section E: Timing
    E.1 confirmation_time           | timestamp     | When the custodian confirmed (null if not yet)
    E.2 confirmation_lag_min        | float         | Minutes between trade and confirmation
    E.3 payin_cutoff_time           | timestamp     | Deadline to deliver shares or funds
    E.4 minutes_to_cutoff           | float         | Time left at scoring moment
    E.5 is_confirmed                | bool          | Confirmed at scoring time
'''

# ---------------------------------
# General Configurations

RANDOM_SEED = 46

# Assumed pay-in deadline
PAYIN_CUTOFF_TIME = "10:30:00"

# Assumed scoring moment relative to the cutoff
MIN_SCORING_OFFSET_MIN = -180
MAX_SCORING_OFFSET_MIN = 60

# Probability that confirmation has happened by scoring time
CONFIRMATION_PROBABILITY = 0.80

# Assumed confirmation lag range
MIN_CONFIRMATION_LAG_MIN = 1
MAX_CONFIRMATION_LAG_MIN = 180

# ---------------------------------
# Generate records

def generate_e(df: pd.DataFrame, n: int) -> pd.DataFrame:

    rng = np.random.default_rng(RANDOM_SEED)

    # data check
    required_columns = [
        "trade_time",
        "settlement_date",
        "requires_custodian_confirmation"
    ]

    if df[required_columns].isna().any().any():
        raise ValueError(
            "Required columns from previous sections are missing."
        )

    # E1. Pay-in Cutoff Time
    df["payin_cutoff_time"] = (
        pd.to_datetime(df["settlement_date"]).dt.normalize()
        + pd.to_timedelta(PAYIN_CUTOFF_TIME)
    )

    # E2. Scoring Moment
    scoring_offsets = rng.uniform(
        MIN_SCORING_OFFSET_MIN,
        MAX_SCORING_OFFSET_MIN,
        size=n
    )

    scoring_times = (
        df["payin_cutoff_time"]
        + pd.to_timedelta(scoring_offsets, unit="m")
    )

    # E3. Confirmation Status
    confirmation_required = (
        df["requires_custodian_confirmation"].to_numpy(dtype=bool)
    )

    confirmed = (
        rng.random(n) < CONFIRMATION_PROBABILITY
    ) & confirmation_required

    df["is_confirmed"] = confirmed

    # E4. Confirmation Lag and Confirmation Time
    confirmation_lags = rng.uniform(
        MIN_CONFIRMATION_LAG_MIN,
        MAX_CONFIRMATION_LAG_MIN,
        size=n
    )

    confirmation_times = (
        pd.to_datetime(df["trade_time"])
        + pd.to_timedelta(confirmation_lags, unit="m")
    )

    # Confirmation must happen before the scoring moment.
    confirmation_times = confirmation_times.where(
        confirmation_times <= scoring_times
    )

    # Store confirmation timestamps only for confirmed trades.
    df["confirmation_time"] = confirmation_times.where(
        df["is_confirmed"],
        pd.NaT
    )

    # Calculate actual lag for confirmed trades.
    actual_lags = (
        df["confirmation_time"]
        - pd.to_datetime(df["trade_time"])
    ).dt.total_seconds() / 60

    df["confirmation_lag_min"] = actual_lags

    # E5. Minutes to Cutoff
    df["minutes_to_cutoff"] = (
        df["payin_cutoff_time"] - scoring_times
    ).dt.total_seconds() / 60

    return df