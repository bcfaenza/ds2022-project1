from pathlib import Path
import pandas as pd


def extract_penguins(csv_path: str | Path) -> pd.DataFrame:
    """Read raw penguin records from a CSV file."""
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"Input CSV not found: {path}")
    return pd.read_csv(path)
