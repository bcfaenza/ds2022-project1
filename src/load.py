from pathlib import Path
import pandas as pd


def load_summary(summary_df: pd.DataFrame, output_path: str | Path) -> Path:
    """Write the transformed summary DataFrame to a CSV file."""
    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    summary_df.to_csv(out_path, index=False)
    return out_path
