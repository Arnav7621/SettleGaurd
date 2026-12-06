import pandas as pd
from utils.loader import load_reference_data

'''
Generates Section F records

Section F: History and Market Context
    F.1 client_fail_rate_30d            | float         | Client's past failure rate
    F.2 custodian_fail_rate_30d         | float         | Custodian's past failure rate
    F.3 security_delivery_pct           | float         | % of volume that is actual delivery (from NSE data)
    F.4 adv_20d                         | float         | 20-day average daily volume
    F.5 qty_to_adv_ratio                | float         | quantity / adv_20d; high means illiquid for this size
    F.6 volatility_20d                  | float         | Recent price volatility
    F.7 is_price_band_stock             | bool          | Stock under tight circuit limits
    F.8 is_expiry_day                   | bool          | F&O expiry day
    F.9 is_month_end                    | bool          | Month-end flag
    F.10is_market_holiday_adjacent      | bool          | Next to a holiday
'''

# ---------------------------------
# Source Reference Data

CLIENTS = load_reference_data("clients.yaml")["clients"]

CUSTODIANS = load_reference_data("custodians.yaml")["custodians"]

SECURITIES = load_reference_data("securities.yaml")["securities"]

DATES = load_reference_data("dates.yaml")["dates"]

# ---------------------------------
# Reference Data Lookup

CLIENT_LOOKUP = {
    client["client_id"]: client
    for client in CLIENTS
}

CUSTODIAN_LOOKUP = {
    custodian["custodian_id"]: custodian
    for custodian in CUSTODIANS
}

SECURITY_LOOKUP = {
    security["isin"]: security
    for security in SECURITIES
}

# ---------------------------------
# Calendar Configurations

MONTH_END_DATES = {
    pd.Timestamp(date).date()
    for date in DATES["month_end_dates"]
}

EXPIRY_DATES = {
    pd.Timestamp(date).date()
    for date in DATES["expiry_dates"]
}

MARKET_HOLIDAYS = {
    pd.Timestamp(date).date()
    for date in DATES["market_holidays"]
}

# Dates immediately before or after a market holiday
HOLIDAY_ADJACENT_DATES = {
    adjacent_date
    for holiday in MARKET_HOLIDAYS
    for adjacent_date in [
        holiday - pd.Timedelta(days=1),
        holiday + pd.Timedelta(days=1)
    ]
}

# ---------------------------------
# Generate Records

def generate_f(df: pd.DataFrame, n: int) -> pd.DataFrame:

    # data check

    required_columns = [
        "client_id",
        "custodian_id",
        "isin",
        "quantity",
        "trade_date"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if df[["client_id", "isin", "quantity", "trade_date"]].isna().any().any():
        raise ValueError(
            "Required input fields contain missing values."
        )

    # client and custodian history

    unknown_clients = set(df["client_id"]) - set(CLIENT_LOOKUP)

    if unknown_clients:
        raise ValueError(
            f"Unknown client IDs: {unknown_clients}"
        )

    # F1. client_fail_rate_30d
    df["client_fail_rate_30d"] = df["client_id"].map(
        {
            client_id: client["history"]["fail_rate_30d"]
            for client_id, client in CLIENT_LOOKUP.items()
        }
    )

    custodian_fail_rates = {
        custodian_id: custodian["history"]["fail_rate_30d"]
        for custodian_id, custodian in CUSTODIAN_LOOKUP.items()
    }

    unknown_custodians = (
        set(df["custodian_id"].dropna())
        - set(custodian_fail_rates)
    )

    if unknown_custodians:
        raise ValueError(
            f"Unknown custodian IDs: {unknown_custodians}"
        )

    # Non-applicable custodian history is represented as 0.0.
    # F2. custodian_fail_rate_30d

    df["custodian_fail_rate_30d"] = (
        df["custodian_id"]
        .map(custodian_fail_rates)
        .fillna(0.0)
    )

    # Security Market Context

    unknown_securities = set(df["isin"]) - set(SECURITY_LOOKUP)

    if unknown_securities:
        raise ValueError(
            f"Unknown ISINs: {unknown_securities}"
        )

    # F3. security_delivery_pct 
    df["security_delivery_pct"] = df["isin"].map(
        {
            isin: security["market"]["security_delivery_pct"]
            for isin, security in SECURITY_LOOKUP.items()
        }
    )

    # F4. adv_20d
    df["adv_20d"] = df["isin"].map(
        {
            isin: security["market"]["adv_20d"]
            for isin, security in SECURITY_LOOKUP.items()
        }
    )

    # F6. volatility_20d
    df["volatility_20d"] = df["isin"].map(
        {
            isin: security["market"]["volatility_20d"]
            for isin, security in SECURITY_LOOKUP.items()
        }
    )

    # F7. is_price_band_stock
    df["is_price_band_stock"] = df["isin"].map(
        {
            isin: security["market"]["is_price_band_stock"]
            for isin, security in SECURITY_LOOKUP.items()
        }
    )

    if (df["adv_20d"] <= 0).any():
        raise ValueError("ADV values must be greater than zero.")

    # F5. qty_to_adv_ratio
    df["qty_to_adv_ratio"] = (
        df["quantity"] / df["adv_20d"]
    )

    # Retrieve Calendar Context

    trade_dates = pd.to_datetime(df["trade_date"]).dt.date

    # F8. Expiry Day
    df["is_expiry_day"] = trade_dates.isin(EXPIRY_DATES)

    # F9. Month End
    df["is_month_end"] = trade_dates.isin(MONTH_END_DATES)

    # F10. Market Holiday Adjacent
    df["is_market_holiday_adjacent"] = (
        trade_dates.isin(HOLIDAY_ADJACENT_DATES)
    )

    return df