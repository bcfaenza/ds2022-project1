from pathlib import Path
import pandas as pd

from src.extract import extract_penguins
from src.load import load_summary
from src.pipeline import run_pipeline
from src.transform import transform_penguins


def test_extraction_reads_expected_records_and_fields(tmp_path: Path) -> None:
    """Extraction: a known input CSV produces the expected rows and columns."""
    sample_csv = tmp_path / "extract_input.csv"
    sample_csv.write_text(
        "species,island,body_mass_g\n"
        "Adelie,Torgersen,3750\n"
        "Gentoo,Biscoe,5100\n",
        encoding="utf-8",
    )

    df = extract_penguins(sample_csv)

    assert len(df) == 2
    assert list(df.columns) == ["species", "island", "body_mass_g"]
    assert df.loc[0, "species"] == "Adelie"
    assert df.loc[1, "body_mass_g"] == 5100


def test_transformation_calculates_expected_metrics() -> None:
    """Transformation: valid rows convert grams to kg and aggregate accurately."""
    input_df = pd.DataFrame(
        {
            "species": ["Adelie", "Adelie", "Chinstrap"],
            "island": ["Torgersen", "Torgersen", "Dream"],
            "body_mass_g": [3500, 4500, 4000],
        }
    )

    summary_df, rejected_count = transform_penguins(input_df)

    assert rejected_count == 0
    assert list(summary_df.columns) == [
        "species",
        "island",
        "record_count",
        "avg_body_mass_kg",
        "min_body_mass_kg",
        "max_body_mass_kg",
    ]

    adelie_row = summary_df[summary_df["species"] == "Adelie"].iloc[0]
    assert adelie_row["record_count"] == 2
    assert adelie_row["avg_body_mass_kg"] == 4.0
    assert adelie_row["min_body_mass_kg"] == 3.5
    assert adelie_row["max_body_mass_kg"] == 4.5


def test_invalid_or_missing_data_is_rejected_and_counted() -> None:
    """Invalid/missing data: rows with missing, non-numeric, or non-positive mass are rejected."""
    messy_df = pd.DataFrame(
        {
            "species": ["Adelie", "Gentoo", "Chinstrap", "Adelie", ""],
            "island": ["Torgersen", "Biscoe", "Dream", "Torgersen", "Dream"],
            "body_mass_g": ["3600", None, "not_a_number", "-100", "3800"],
        }
    )

    summary_df, rejected_count = transform_penguins(messy_df)

    assert rejected_count == 4
    assert len(summary_df) == 1
    assert summary_df.loc[0, "species"] == "Adelie"
    assert summary_df.loc[0, "island"] == "Torgersen"
    assert summary_df.loc[0, "record_count"] == 1
    assert summary_df.loc[0, "avg_body_mass_kg"] == 3.6


def test_loading_writes_expected_csv(tmp_path: Path) -> None:
    """Loading: saved CSV contains expected columns and summary values."""
    summary_df = pd.DataFrame(
        {
            "species": ["Gentoo"],
            "island": ["Biscoe"],
            "record_count": [2],
            "avg_body_mass_kg": [5.25],
            "min_body_mass_kg": [5.0],
            "max_body_mass_kg": [5.5],
        }
    )
    out_file = tmp_path / "nested" / "summary.csv"

    saved_path = load_summary(summary_df, out_file)
    loaded_df = pd.read_csv(saved_path)

    assert saved_path.exists()
    assert list(loaded_df.columns) == list(summary_df.columns)
    assert len(loaded_df) == 1
    assert loaded_df.loc[0, "avg_body_mass_kg"] == 5.25


def test_complete_pipeline_on_sample_data(tmp_path: Path) -> None:
    """Complete pipeline: running extract -> transform -> load on sample CSV matches expected output."""
    container_sample = Path("/app/data/sample_penguins.csv")
    repo_sample = Path("data/sample_penguins.csv")
    input_csv = container_sample if container_sample.exists() else repo_sample
    output_csv = tmp_path / "penguin_summary.csv"

    result_path = run_pipeline(input_csv, output_csv)
    result_df = pd.read_csv(result_path)

    assert result_path.exists()
    assert list(result_df.columns) == [
        "species",
        "island",
        "record_count",
        "avg_body_mass_kg",
        "min_body_mass_kg",
        "max_body_mass_kg",
    ]
    assert len(result_df) == 3
    assert result_df.loc[0, "species"] == "Adelie"
    assert result_df.loc[0, "record_count"] == 9
