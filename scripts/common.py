"""Folders and small helpers shared by all steps."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CODING = ROOT / "data" / "coding"
BUILD = ROOT / "build"          # everything the scripts make goes here
BUILD.mkdir(exist_ok=True)
KEY = ["utility_id_eia", "state", "year"]


def coding(name):
    """A hand-coded table from data/coding, all cells as text, empty cells as ''."""
    return pd.read_csv(CODING / name, dtype=str, keep_default_na=False, encoding="utf-8")


def pudl(name, columns=None):
    """A raw PUDL table, with a year column added."""
    d = pd.read_parquet(RAW / "pudl" / f"{name}.parquet", columns=columns)
    if "report_date" in d:
        d["year"] = pd.to_datetime(d["report_date"]).dt.year
    return d


def last(text):
    """Last year of a period; an empty cell means still running."""
    return int(text) if text else 9999
