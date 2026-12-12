# ds2022-project1

# Palmer Penguins Containerized ETL Pipeline

A containerized Python ETL pipeline that reads a fixed sample of Palmer Penguins records, filters out invalid or missing rows, computes summary body-mass statistics by species and island, logs run metrics, and writes the summary CSV to a mounted host output directory.

## Data Source & Attribution

- **Dataset:** Palmer Penguins sample (`data/sample_penguins.csv`), based on the Palmer Archipelago penguins dataset originally collected by Dr. Kristen Gorman and the Palmer Station Long Term Ecological Research (LTER) Program.

## Architecture

![Pipeline Architecture](assets/architecture.png)

- **Input source:** `data/sample_penguins.csv` (a 20-line CSV sample—header plus 19 data rows including invalid/missing rows), mounted from the host into `/app/data/sample_penguins.csv` (or overridden via `--input` / `INPUT_PATH`).
- **Extract (`src/extract.py`):** Verifies the input file exists and reads the CSV into a Pandas DataFrame via `extract_penguins(csv_path)`.
- **Transform (`src/transform.py`):** Filters out rows with missing/invalid `species` or `island` or missing/non-numeric/non-positive `body_mass_g` (tracking `rejected_count`), converts `body_mass_g` to `body_mass_kg`, and aggregates `record_count`, `avg_body_mass_kg`, `min_body_mass_kg`, and `max_body_mass_kg` grouped by `species` and `island`.
- **Load (`src/load.py`):** Creates parent directories if needed and writes the summary DataFrame to CSV via `load_summary(summary_df, output_path)`.
- **Orchestrator & Run Metrics (`src/pipeline.py`):** Runs the pipeline stages in sequence and prints run metrics—**records read**, **records rejected**, **records written**, and **elapsed time**—along with the saved output path.
- **Container boundary & persistence:** All stages execute inside a single Docker container (`penguins-etl`). Mounting `$(pwd)/output` to `/app/output` ensures `output/penguin_summary.csv` persists on the host after the container exits.

## Build, Run, and Test Commands

Build the Docker image from the project root:

```bash
docker build -t penguins-etl .
```

Run the container with host input and output volume mounts:

```bash
docker run --rm \
  -v "$(pwd)/data:/app/data" \
  -v "$(pwd)/output:/app/output" \
  penguins-etl
```

## Run Tests

```bash
pytest
```

## Pull and Run from GitHub Container Registry

Pull and run the published `0.1.0` image directly from `ghcr.io`:

```bash
docker pull ghcr.io/bcfaenza/penguins-etl:0.1.0
docker run --rm \
  -v "$(pwd)/data:/app/data" \
  -v "$(pwd)/output:/app/output" \
  ghcr.io/bcfaenza/penguins-etl:0.1.0
```
