from pathlib import Path
import pandas as pd


def load_csv(path: str) -> pd.DataFrame:
    path_obj = Path(path)
    if not path_obj.exists():
        raise FileNotFoundError(f"CSV file not found: {path}")
    return pd.read_csv(path_obj)


def load_data(source: str) -> pd.DataFrame:
    source_path = Path(source)
    if source_path.suffix.lower() in {".csv", ".tsv"}:
        return load_csv(source)
    raise ValueError(
        f"Unsupported data source '{source}'. Currently only CSV/TSV local files are supported."
    )
