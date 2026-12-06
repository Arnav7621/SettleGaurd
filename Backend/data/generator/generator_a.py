import pandas as pd
import numpy as np
from utils.loader import load_reference_data

'''
Generates Section A records

Section A: Trade Identity
    A.1 trade_id            | string        | Unique ID
    A.2 trade_date          | date          | Day the trade happened
    A.3 settlement_date     | date          | Due date (T+1, or T+0 for the optional same-day segment)
    A.4 settlement_cycle    | category      | T+1 or T+0
    A.5 exchange            | category      | NSE or BSE
    A.6 clearing_corp       | category      | NCL or ICCL
    A.7 depository          | category      | NSDL or CDSL
    A.8 isin                | string        | Security ID
    A.9 symbol              | string        | Ticker       
'''

# ---------------------------------
# General Configurations

RANDOM_SEED = 42

T0_PROBABILITY = 0.10

CLEARING_CORP_MAPPING = {
    "NSE": "NCL",
    "BSE": "ICCL"
}

# ---------------------------------
# Source Reference Data

# NOTE: Loading reference data separately for now. To be fixed in later versions.

DATES = load_reference_data("dates.yaml")["dates"]

START_DATE = DATES["dataset_start_date"]
END_DATE = DATES["dataset_end_date"]

# Load trade related references
def load_references():

    # Sources reference data from shared/reference_data/

    securities = load_reference_data("securities.yaml")["securities"]
    exchanges = load_reference_data("exchanges.yaml")["exchanges"]
    clearing_corps = load_reference_data("clearing_corps.yaml")["clearing_corporations"]
    depositories = load_reference_data("depositories.yaml")["depositories"]

    return securities, exchanges, clearing_corps, depositories

# Generate Records

def generate_a(df: pd.DataFrame, n: int) -> pd.DataFrame:

    # random generator instance
    rng = np.random.default_rng(RANDOM_SEED)

    # Load reference data
    securities, exchanges, clearing_corps, depositories = (
        load_references()
    )

    # data checks
    if not securities or not exchanges or not clearing_corps or not depositories:
        raise ValueError("One or more Section A reference files are empty.")

    if not set(CLEARING_CORP_MAPPING.values()).issubset(set(clearing_corps)):
        raise ValueError("Clearing corporation mapping contains unknown values.")

    
    # Initialize rows
    df = df.reindex(range(n))

    # A1. Trade ID
    df["trade_id"] = [
        f"SGT-{i:06d}" for i in range(1, n + 1)
    ]

    # A2. Trade Date
    available_dates = pd.date_range(
        start=START_DATE,
        end=END_DATE,
        freq="D"
    )

    # data check
    if available_dates.empty:
        raise ValueError("Invalid trade date range.")

    df["trade_date"] = rng.choice(
        available_dates,
        size=n
    )

    # A3. Settlement Cycle
    df["settlement_cycle"] = rng.choice(
        ["T+1", "T+0"],
        size=n,
        p=[1 - T0_PROBABILITY, T0_PROBABILITY]
    )

    # A4. Settlement Date
    settlement_offsets = np.where(
        df["settlement_cycle"] == "T+1",
        1,
        0
    )

    df["settlement_date"] = (
        df["trade_date"]
        + pd.to_timedelta(settlement_offsets, unit="D")
    )

    # A5. Exchange
    df["exchange"] = rng.choice(
        exchanges,
        size=n
    )

    # A6. Clearing Corporation
    df["clearing_corp"] = df["exchange"].map(
        CLEARING_CORP_MAPPING
    )

    # A7. Depository
    df["depository"] = rng.choice(
        depositories,
        size=n
    )

    # A8 & A9. ISIN and Symbol
    selected_indices = rng.integers(
        low=0,
        high=len(securities),
        size=n
    )

    selected_securities = [
        securities[i] for i in selected_indices
    ]

    df["isin"] = [
        security["isin"] for security in selected_securities
    ]

    df["symbol"] = [
        security["symbol"] for security in selected_securities
    ]

    return df