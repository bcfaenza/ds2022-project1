import argparse
import os
from pathlib import Path
import time

from src.extract import extract_penguins
from src.load import load_summary
from src.transform import transform_penguins


def run_pipeline(input_path: str | Path, output_path: str | Path) -> Path:
    """Execute extract, transform, and load stages in sequence with run metrics."""
    start_time = time.perf_counter()

    raw_df = extract_penguins(input_path)
    records_read = len(raw_df)

    summary_df, rejected_count = transform_penguins(raw_df)
    records_written = len(summary_df)

    saved_path = load_summary(summary_df, output_path)
    elapsed_seconds = time.perf_counter() - start_time

    print("=== ETL Run Metrics ===")
    print(f"Records read:    {records_read}")
    print(f"Records rejected:{rejected_count}")
    print(f"Records written: {records_written}")
    print(f"Elapsed time:    {elapsed_seconds:.3f}s")
    print(f"Output saved to: {saved_path}")

    return saved_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Palmer Penguins ETL pipeline.")
    parser.add_argument(
        "--input",
        default=os.getenv("INPUT_PATH", "/app/data/sample_penguins.csv"),
        help="Path to input CSV",
    )
    parser.add_argument(
        "--output",
        default=os.getenv("OUTPUT_PATH", "/app/output/penguin_summary.csv"),
        help="Path to output CSV",
    )
    args = parser.parse_args()
    run_pipeline(args.input, args.output)


if __name__ == "__main__":
    main()
