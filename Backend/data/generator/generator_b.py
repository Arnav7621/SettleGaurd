import pandas as pd
import numpy as np

from utils.loader import load_reference_data

'''
Generates Section B records

Section B: Trade Details
    B.1 side                | categorry     | BUY or SELL (from our client's view)
    B.2 quantity            | int           | Number of shares
    B.3 price               | float         | Price per share (INR)
    B.4 notional_inr        | float         | quantity * price
    B.5 trade_time          | timestamp     | when it was executed           
'''

# ---------------------------------
# Source Reference data from shared/reference_data/trade_details.yaml

TRADE_DETAILS = load_reference_data("trade_details.yaml")["trade_details"]

# ---------------------------------
# General Configurations

RANDOM_SEED = 43

# ---------------------------------
# Generate Records

def generate_b(df: pd.DataFrame, n: int) -> pd.DataFrame:

    rng = np.random.default_rng(43)

    # B1. Side
    side_config = TRADE_DETAILS["sides"]

    df["side"] = rng.choice(
        side_config["values"],
        size=n,
        p=side_config["probabilities"]
    )

    # B2. Quantity
    quantity_config = TRADE_DETAILS["quantity"]

    df["quantity"] = rng.integers(
        low=quantity_config["min"],
        high=quantity_config["max"] + 1,
        size=n
    )

     # B3. Price
    price_config = TRADE_DETAILS["price"]

    df["price"] = np.round(
        rng.uniform(
            low=price_config["min"],
            high=price_config["max"],
            size=n
        ),
        decimals=price_config["precision"]
    )

    # B4. Notional
    df["notional_inr"] = (
        df["quantity"] * df["price"]
    ).round(2)

     # B5. Trade Time
    session_config = TRADE_DETAILS["trading_session"]

    market_open = pd.Timedelta(
        session_config["market_open"]
    ).total_seconds()

    market_close = pd.Timedelta(
        session_config["market_close"]
    ).total_seconds()

    trade_seconds = rng.integers(
        low=int(market_open),
        high=int(market_close) + 1,
        size=n
    )

    df["trade_time"] = (
        pd.to_datetime(df["trade_date"]).dt.normalize()
        + pd.to_timedelta(trade_seconds, unit="s")
    )

    return df