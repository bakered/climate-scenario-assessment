# Climate Scenario Assessment — IAM + FaIR + pyam

A reproducible research pipeline that:
1. Ingests IPCC AR6 IAM scenario data in IAMC format via **pyam**
2. Disaggregates global pathways to country level with **aneris** / **silicone**
3. Runs each pathway through the **FaIR** reduced-complexity climate emulator
4. Benchmarks results against current **NDC pledges** — replicating the core methodology of the [Climate Action Tracker](https://climateactiontracker.org/)

Built as a portfolio project demonstrating the exact Python stack for climate research software engineering roles.

## Pipeline stages

| Stage | Description | Key package |
|-------|-------------|-------------|
| 1 | Ingest & explore AR6 scenarios | `pyam` |
| 2 | Downscale global → country emissions | `aneris`, `silicone` |
| 3 | Climate emulation (emissions → temperature) | `fair` |
| 4 | NDC policy comparison & rating | `pandas`, `plotly` |

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

## Data

- **AR6 scenarios**: register at [data.ece.iiasa.ac.at](https://data.ece.iiasa.ac.at), download AR6 scenario CSV, place in `data/raw/`
- **Historical emissions**: EDGAR v8 country-level GHG (auto-downloaded by pipeline)
- **NDC pledges**: curated from UNFCCC NDC registry (included in `data/raw/ndc_pledges.csv`)

## Running the pipeline

```bash
python scripts/run_pipeline.py --scenarios data/raw/AR6_scenarios.csv
```

Or step through the notebooks in order (`notebooks/01_` → `04_`).

## Tests

```bash
pytest --cov=src/climate_assessment
```

## CV talking point

> "Built a reproducible pipeline ingesting IPCC AR6 IAM scenarios via pyam, downscaling to country level with aneris, running through FaIR to produce temperature trajectories, and benchmarking against NDC pledges — replicating the core methodology of the Climate Action Tracker."
