from pathlib import Path
import pandas as pd
from .schema_loader import initialize_schema

# ---------------------------------
# load generators for individual sections

from .generator_a import generate_a
from .generator_b import generate_b
from .generator_c import generate_c
from .generator_d import generate_d
from .generator_e import generate_e
from .generator_f import generate_f
from .generator_g import generate_g

'''
Generates Trades Dataset
'''

# ---------------------------------
# General Configuration

DATASET_SIZE = 1000
OUTPUT_FILENAME = "trade_dataset.csv"

# ---------------------------------
# Output Paths
GENERATOR_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = GENERATOR_DIR.parent / "store"

# ---------------------------------
# generate dataset

def generate_dataset(n: int):

    '''
    Generate Dataset
    '''

    # load schema
    schema = initialize_schema()
    # empty dataframe
    df = schema["dataframe"]

    # generate individual sections
    df = generate_a(df, n)
    df = generate_b(df, n)
    df = generate_c(df, n)
    df = generate_d(df, n)
    df = generate_e(df, n)
    df = generate_f(df, n)
    df = generate_g(df, n)

    return df

# ---------------------------------
# export dataset (to csv for now)

def export_dataset(df: pd.DataFrame) -> None:
    
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT_DIR / OUTPUT_FILENAME

    df.to_csv(output_path, index=False)

    print(f"\nDataset exported successfully: {output_path}")

# ---------------------------------
# main function

def main() -> None:
    
    print("=" * 55)
    print("       SETTLEGUARD AI - DATASET GENERATOR")
    print("=" * 55)

    print(f"\nGenerating {DATASET_SIZE} trades...")

    df = generate_dataset(DATASET_SIZE)

    print("\nDataset generation completed.")
    print("-" * 55)

    print(f"Rows    : {df.shape[0]}")
    print(f"Columns : {df.shape[1]}")

    print("\nDataset preview:")
    print(df.head())

    print("\nFailure distribution:")
    print(df["failed"].value_counts().sort_index())

    print("\nFailure reasons:")
    print(df["fail_reason"].value_counts(dropna=False))

    export_dataset(df)

    print("\nGeneration process finished.")
    print("=" * 55)


'''
# [Testing]
print(df.shape)
print(df)
'''

if __name__ == "__main__":
    '''
    [Testing]
    dataset = generate_dataset(1000)
    print(dataset.head())
    '''

    main()