"""Stage 1: load and filter IPCC AR6 scenario data via pyam."""

import zipfile
from pathlib import Path

import pandas as pd
import pyam

# Canonical filenames as downloaded from IIASA
_WORLD_CSV = "AR6_Scenarios_Database_World_v1.1.csv"
_META_XLSX = "AR6_Scenarios_Database_metadata_indicators_v1.1.xlsx"
_ISO3_CSV = "AR6_Scenarios_Database_ISO3_v1.1.csv"

# C1 = 1.5°C with no/limited overshoot (the most ambitious)
# C2 = 1.5°C with high overshoot
# C3 = 2°C
# C4–C8 = higher warming
CATEGORY_LABELS = {
    "C1": "1.5°C — no/limited overshoot",
    "C2": "1.5°C — high overshoot",
    "C3": "2°C",
    "C4": "2°C — high overshoot",
    "C5": "2.5°C",
    "C6": "3°C",
    "C7": "4°C",
    "C8": ">4°C",
}


def ensure_extracted(zip_path: Path, filename: str, dest_dir: Path) -> Path:
    """Extract `filename` from `zip_path` into `dest_dir` if not already present."""
    dest = dest_dir / filename
    if dest.exists():
        return dest
    print(f"Extracting {filename} from {zip_path.name} …")
    with zipfile.ZipFile(zip_path) as z:
        z.extract(filename, dest_dir)
    print(f"  → {dest} ({dest.stat().st_size / 1e6:.0f} MB)")
    return dest


def load_ar6(
    data_dir: Path | str,
    attach_metadata: bool = True,
) -> pyam.IamDataFrame:
    """Load the AR6 World scenario database and optionally attach category metadata.

    Handles extraction from the IIASA-named zip files automatically.

    Parameters
    ----------
    data_dir:
        Path to the directory containing the downloaded AR6 zip/csv files.
    attach_metadata:
        If True, join the metadata indicators (including Category C1–C8) onto
        the IamDataFrame so scenarios can be filtered by category.

    Returns
    -------
    pyam.IamDataFrame
        The full AR6 World scenario database with metadata attached.
    """
    data_dir = Path(data_dir)

    # Find the World CSV (may be inside a zip)
    csv_path = data_dir / _WORLD_CSV
    if not csv_path.exists():
        zips = list(data_dir.glob(f"*{_WORLD_CSV}*.zip")) + list(
            data_dir.glob(f"*World*v1.1*.zip")
        )
        if not zips:
            raise FileNotFoundError(
                f"Cannot find {_WORLD_CSV} or its zip in {data_dir}. "
                "Download from https://data.ece.iiasa.ac.at"
            )
        csv_path = ensure_extracted(zips[0], _WORLD_CSV, data_dir)

    print(f"Loading AR6 scenarios from {csv_path.name} (this takes ~1–2 min) …")
    df = pyam.IamDataFrame(csv_path)
    n_scen  = df.meta.index.get_level_values('scenario').nunique()
    n_model = df.meta.index.get_level_values('model').nunique()
    print(f"  Loaded: {len(df.data):,} data rows, {n_scen} scenarios, {n_model} models")

    if attach_metadata:
        meta_path = data_dir / _META_XLSX
        if not meta_path.exists():
            zips = list(data_dir.glob(f"*metadata*v1.1*.zip"))
            if zips:
                meta_path = ensure_extracted(zips[0], _META_XLSX, data_dir)

        if meta_path.exists():
            print(f"Attaching metadata from {meta_path.name} …")
            df.load_meta(meta_path)
            print(f"  Metadata columns added: {list(df.meta.columns[:6])} …")
        else:
            print("Warning: metadata file not found — category filtering unavailable")

    return df


def filter_category(
    df: pyam.IamDataFrame,
    categories: str | list[str],
) -> pyam.IamDataFrame:
    """Return scenarios belonging to the given AR6 warming category/categories.

    Parameters
    ----------
    categories:
        e.g. 'C1' or ['C1', 'C2']
    """
    if isinstance(categories, str):
        categories = [categories]
    return df.filter(Category=categories)
