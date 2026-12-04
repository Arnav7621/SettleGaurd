
import sys
from pathlib import Path


# --------------------------------------------------
# Project Path Configuration
# --------------------------------------------------

DATA_DIR = Path(__file__).resolve().parent

# Ensure Backend/data is available for imports
if str(DATA_DIR) not in sys.path:
    sys.path.insert(0, str(DATA_DIR))


# --------------------------------------------------
# Pipeline Imports
# --------------------------------------------------

from generator.generator import main as run_generator


# --------------------------------------------------
# Main Entry Point
# --------------------------------------------------

def main() -> None:
    print("=" * 55)
    print("       SETTLEGUARD AI - DATA PIPELINE")
    print("=" * 55)

    run_generator()

    print("\nData pipeline execution completed.")


if __name__ == "__main__":
    main()
