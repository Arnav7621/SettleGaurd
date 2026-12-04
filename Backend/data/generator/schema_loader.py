from pathlib import Path
import yaml
import pandas as pd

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
# Load YAML files

def load_yaml(file_path: Path) -> dict:

    '''
    Loads required YAML schema file
    '''

    if not file_path.exists():
        raise FileNotFoundError( f"Schema File Not Found At: {file_path}" )

    with file_path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file)

    # [Testing]
    # print(data)

    if not isinstance(data, dict):
        raise ValueError(
            f"Invalid YAML file At: {file_path}"
        )

    return data

# ---------------------------------
# Load schema from YAML files

def load_schema() -> dict:

    '''
    Loads Schema from YAML file
    '''

    trade_schema = load_yaml(TRADE_SCHEMA_PATH)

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
        component_path = SCHEMA_DIR / component_file

        component_data = load_yaml(component_path)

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

    schema = load_schema()

    dataframe = initialize_df(schema)

    return {
        "metadata": schema["metadata"],
        "columns": schema["columns"],
        "column_names": schema["column_names"],
        "dataframe": dataframe
    }

'''
[Testing]

if __name__ == "__main__":
    load_yaml(TRADE_SCHEMA_PATH)
'''