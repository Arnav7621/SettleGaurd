import pandas as pd
import numpy as np

from utils.loader import load_reference_data

'''
Generates Section C records

Section C: Client and Custodian
    C.1 client_id                       | string        | Client identifier
    C.2 client_type                     | category      | RETAIL, HNI, FPI, MUTUAL_FUND, PROPRIETARY
    C.3 custodian_id                    | string        | Custodian bank, null for retail and proprietary
    C.4 requires_custodian_confirmation | bool          | True for institutional trades
'''

# ---------------------------------
# General Configurations

RANDOM_SEED = 44

# ---------------------------------
# Source Reference Data

def load_references():

    # Sources reference data from shared/reference_data/

    clients = load_reference_data("clients.yaml")["clients"]
    custodians = load_reference_data("custodians.yaml")["custodians"]
    return clients, custodians


# ---------------------------------
# Generate Records

def generate_c(df: pd.DataFrame, n: int) -> pd.DataFrame:

    rng = np.random.default_rng(RANDOM_SEED)

    clients, custodians = load_references()

    # data check
    if not clients:
        raise ValueError("Client reference data is empty.")

    if not custodians:
        raise ValueError("Custodian reference data is empty.")

    # Validate client-custodian relationships

    custodian_ids = {
        custodian["custodian_id"]
        for custodian in custodians
    }

    for client in clients:

        is_institutional = client["is_institutional"]
        custodian_id = client.get("custodian_id")

        if is_institutional and not custodian_id:
            raise ValueError(
                f"{client['client_id']} requires a custodian."
            )

        if not is_institutional and custodian_id is not None:
            raise ValueError(
                f"{client['client_id']} should not have a custodian."
            )

        if custodian_id is not None and custodian_id not in custodian_ids:
            raise ValueError(
                f"Unknown custodian ID: {custodian_id}"
            )
    
    # Select clients for each trade
    selected_indices = rng.integers(
        low=0,
        high=len(clients),
        size=n
    )

    selected_clients = [
        clients[i] for i in selected_indices
    ]

    # C1. Client ID
    df["client_id"] = [
        client["client_id"]
        for client in selected_clients
    ]

    # C2. Client Type
    df["client_type"] = [
        client["client_type"]
        for client in selected_clients
    ]

    # C3. Custodian ID
    df["custodian_id"] = [
        client.get("custodian_id")
        for client in selected_clients
    ]

    # C4. Custodian Confirmation Requirement
    df["requires_custodian_confirmation"] = [
        client["is_institutional"]
        for client in selected_clients
    ]

    return df