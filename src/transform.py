import pandas as pd


def transform_penguins(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Filter invalid/missing rows, add body_mass_kg, and summarize by species and island."""
    required_cols = {"species", "island", "body_mass_g"}
    missing_cols = required_cols - set(df.columns)
    if missing_cols:
        raise ValueError(f"Missing required columns: {sorted(missing_cols)}")

    working = df.copy()
    working["species"] = working["species"].astype(str).str.strip()
    working["island"] = working["island"].astype(str).str.strip()
    working["body_mass_g"] = pd.to_numeric(working["body_mass_g"], errors="coerce")

    # Step 1: handle/reject missing or invalid rows
    valid_mask = (
        working["species"].ne("")
        & working["species"].ne("nan")
        & working["island"].ne("")
        & working["island"].ne("nan")
        & working["body_mass_g"].notna()
        & (working["body_mass_g"] > 0)
    )

    rejected_count = int((~valid_mask).sum())
    cleaned = working.loc[valid_mask].copy()

    # Step 2: create a new column (body mass in kilograms)
    cleaned["body_mass_kg"] = cleaned["body_mass_g"] / 1000.0

    # Step 3: aggregate into a summary table by species and island
    summary = (
        cleaned.groupby(["species", "island"], as_index=False)
        .agg(
            record_count=("body_mass_kg", "count"),
            avg_body_mass_kg=("body_mass_kg", "mean"),
            min_body_mass_kg=("body_mass_kg", "min"),
            max_body_mass_kg=("body_mass_kg", "max"),
        )
    )
    summary["avg_body_mass_kg"] = summary["avg_body_mass_kg"].round(3)
    summary["min_body_mass_kg"] = summary["min_body_mass_kg"].round(3)
    summary["max_body_mass_kg"] = summary["max_body_mass_kg"].round(3)

    return summary, rejected_count
