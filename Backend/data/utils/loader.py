from pathlib import Path
import yaml

DATA_ROOT = Path(__file__).resolve().parents[1]

SCHEMA_DIR = DATA_ROOT / "shared" / "schemas"
REFERENCE_DATA_DIR = DATA_ROOT / "shared" / "reference_data"


def load_yaml(file_path: Path) -> dict:
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    with file_path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file)

    if not isinstance(data, dict):
        raise ValueError(f"Invalid YAML file: {file_path}")

    return data


def load_schema(filename: str) -> dict:
    return load_yaml(SCHEMA_DIR / filename)


def load_reference_data(filename: str) -> dict:
    return load_yaml(REFERENCE_DATA_DIR / filename)