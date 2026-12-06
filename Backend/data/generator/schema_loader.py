import pandas as pd
from pathlib import Path
# import helper functions
from utils.loader import load_schema

'''
Loads the Schema and generates an empty dataframe for data generation
'''

# ---------------------------------
# Path Confifurations

# Root file path
ROOT_FILE = Path(__file__).resolve().parents[1]

# Schema Directory path
SCHEMA_DIR = ROOT_FILE / "shared" / "schemas"

# Trade Schema path
TRADE_SCHEMA_PATH = SCHEMA_DIR / "trade_schema.yaml"

# ---------------------------------
# Load schema from YAML files

def load_trade_schema() -> dict:

    '''
    Loads Schema from YAML file
    '''

    trade_schema = load_schema("trade_schema.yaml")

    schema_metadata = trade_schema.get("schema")

    # metadata check
    if not isinstance(schema_metadata, dict):
        raise ValueError("Invalid master schema definition.")

    components = schema_metadata.get("components")

    # component check
    if not isinstance(components, list) or not components:
        raise ValueError("No schema components defined.")

    # columns empty list
    trade_columns = []

    # extract all components and columns
    for component in components:

        component_file = component["file"]
        component_data = load_schema(component_file)

        columns = component_data.get("columns")

        if not isinstance(columns, list):
            raise ValueError(
                f"Invalid column definitions: {component_file}"
            )   

        trade_columns.extend(columns)

    column_names = [column["name"] for column in trade_columns]

    return {
        "metadata": schema_metadata,
        "columns": trade_columns,
        "column_names": column_names
    }

# ---------------------------------
# Initialize dataframe

def initialize_df(schema: dict) -> pd.DataFrame:
    '''
    Initialize Empty DataFrame
    '''

    column_names = schema["column_names"]
    dataframe = pd.DataFrame(columns=column_names)
    return dataframe

# ---------------------------------
# Initialize Schema

def initialize_schema() -> dict:
    '''
    Load schema definitions and initialize an empty DataFrame
    '''

    schema = load_trade_schema()

    dataframe = initialize_df(schema)

    return {
        "metadata": schema["metadata"],
        "columns": schema["columns"],
        "column_names": schema["column_names"],
        "dataframe": dataframe
    }


# [Testing]

if __name__ == "__main__":
    
    # load schema
    schema = initialize_schema()
    # empty dataframe
    df = schema["dataframe"]

    print(df.shape)
    print(df)
