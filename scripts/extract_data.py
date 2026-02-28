#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Daily mpox downloader + aggregator (OpenDataSUS / e-SUS Sinan Mpox).

Outputs:
- data/processed/mpox_confirmed_monthly_region_last3years.csv
- data/processed/mpox_confirmed_annual_region_last3years.csv
- data/processed/mpox_confirmed_daily_run_log.json

Schedule with cron/systemd/Task Scheduler.
"""

from __future__ import annotations

import os
import json
import time
import zipfile
import hashlib
import sqlite3
import datetime as dt
from pathlib import Path
from typing import Dict, Optional, Tuple, List

import requests
import pandas as pd


# -----------------------------
# Configuration
# -----------------------------

BASE_URL = "https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/mpox/csv"
FILENAME_TEMPLATE = "MPX_{year}_OPENDATASUS.csv.zip"

# Which classi_fin codes you want to count as “confirmed/probable”
# Adjust if you decide a different definition is required.
CONFIRMED_CODES = {1, 2}

# Choose which UF field to prioritize as "residence" vs "notification"
# We'll try in this order:
UF_COLUMNS_PRIORITY = ["co_uf_res", "sg_uf", "sg_uf_not"]

# Use notification date for monthly buckets
DATE_COLUMN = "dt_notific"

DATA_DIR = Path("data")
RAW_DIR = DATA_DIR / "raw"
PROC_DIR = DATA_DIR / "processed"
DB_PATH = DATA_DIR / "mpox.db"

RAW_DIR.mkdir(parents=True, exist_ok=True)
PROC_DIR.mkdir(parents=True, exist_ok=True)

META_PATH = PROC_DIR / "mpox_confirmed_daily_run_log.json"

TIMEOUT = 60
USER_AGENT = "mpox-daily-downloader/1.0 (+https://dadosabertos.saude.gov.br)"


# -----------------------------
# Region mapping (IBGE UF codes)
# -----------------------------
UF_TO_REGION = {
    # Norte
    11: "Norte", 12: "Norte", 13: "Norte", 14: "Norte", 15: "Norte", 16: "Norte", 17: "Norte",
    # Nordeste
    21: "Nordeste", 22: "Nordeste", 23: "Nordeste", 24: "Nordeste", 25: "Nordeste",
    26: "Nordeste", 27: "Nordeste", 28: "Nordeste", 29: "Nordeste",
    # Sudeste
    31: "Sudeste", 32: "Sudeste", 33: "Sudeste", 35: "Sudeste",
    # Sul
    41: "Sul", 42: "Sul", 43: "Sul",
    # Centro-Oeste
    50: "Centro-Oeste", 51: "Centro-Oeste", 52: "Centro-Oeste", 53: "Centro-Oeste",
}


# -----------------------------
# Helpers
# -----------------------------

def now_utc_iso() -> str:
    return dt.datetime.utcnow().replace(microsecond=0).isoformat() + "Z"


def load_meta() -> dict:
    if META_PATH.exists():
        return json.loads(META_PATH.read_text(encoding="utf-8"))
    return {"runs": []}


def save_meta(meta: dict) -> None:
    META_PATH.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")


def head_remote(url: str) -> Tuple[int, Dict[str, str]]:
    r = requests.head(url, timeout=TIMEOUT, headers={"User-Agent": USER_AGENT}, allow_redirects=True)
    return r.status_code, {k.lower(): v for k, v in r.headers.items()}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url: str, dest: Path) -> None:
    with requests.get(url, stream=True, timeout=TIMEOUT, headers={"User-Agent": USER_AGENT}) as r:
        r.raise_for_status()
        tmp = dest.with_suffix(dest.suffix + ".part")
        with tmp.open("wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    f.write(chunk)
        tmp.replace(dest)


def pick_uf_code(df: pd.DataFrame) -> pd.Series:
    """Return a numeric UF code series using the first available column in priority."""
    uf = pd.Series([pd.NA] * len(df))
    for col in UF_COLUMNS_PRIORITY:
        if col in df.columns:
            # co_uf_res and sg_uf* may be strings or numbers; normalize
            series = pd.to_numeric(df[col], errors="coerce")
            uf = uf.fillna(series)
    return uf


def read_zipped_csv(zip_path: Path) -> pd.DataFrame:
    with zipfile.ZipFile(zip_path, "r") as z:
        csv_names = [n for n in z.namelist() if n.lower().endswith(".csv")]
        if not csv_names:
            raise ValueError(f"No CSV found inside {zip_path.name}")
        with z.open(csv_names[0]) as f:
            # OpenDataSUS Mpox CSVs usually use ';'
            df = pd.read_csv(f, sep=";", low_memory=False)
    return df


def aggregate_monthly_region(df: pd.DataFrame) -> pd.DataFrame:
    # Ensure classi_fin numeric
    df["classi_fin"] = pd.to_numeric(df.get("classi_fin"), errors="coerce")

    # Filter “confirmed/probable”
    df = df[df["classi_fin"].isin(CONFIRMED_CODES)].copy()

    # Parse notification date
    if DATE_COLUMN not in df.columns:
        raise ValueError(f"Expected date column '{DATE_COLUMN}' not found.")
    df["date"] = pd.to_datetime(df[DATE_COLUMN], errors="coerce", dayfirst=True)

    # UF -> region
    df["uf_code"] = pick_uf_code(df)
    df = df.dropna(subset=["date", "uf_code"]).copy()
    df["uf_code"] = df["uf_code"].astype(int)

    df["region"] = df["uf_code"].map(UF_TO_REGION)
    df = df.dropna(subset=["region"]).copy()

    # Year-month bucket
    df["year_month"] = df["date"].dt.to_period("M").astype(str)

    out = (
        df.groupby(["year_month", "region"])
          .size()
          .reset_index(name="cases")
          .sort_values(["year_month", "region"])
          .reset_index(drop=True)
    )
    return out


def aggregate_demographics_monthly_region(df: pd.DataFrame) -> pd.DataFrame:
    # Ensure classi_fin numeric
    df["classi_fin"] = pd.to_numeric(df.get("classi_fin"), errors="coerce")

    # Filter “confirmed/probable”
    df = df[df["classi_fin"].isin(CONFIRMED_CODES)].copy()

    # Parse notification date
    if DATE_COLUMN not in df.columns:
        raise ValueError(f"Expected date column '{DATE_COLUMN}' not found.")
    df["date"] = pd.to_datetime(df[DATE_COLUMN], errors="coerce", dayfirst=True)

    # UF -> region
    df["uf_code"] = pick_uf_code(df)
    df = df.dropna(subset=["date", "uf_code"]).copy()
    df["uf_code"] = df["uf_code"].astype(int)

    df["region"] = df["uf_code"].map(UF_TO_REGION)
    df = df.dropna(subset=["region"]).copy()

    # Year-month bucket
    df["year_month"] = df["date"].dt.to_period("M").astype(str)

    # Clean demographics
    demographics = ["cs_sexo", "nu_idade_n", "cs_raca"]
    for col in demographics:
        if col not in df.columns:
            df[col] = "Desconhecido"
        else:
            df[col] = df[col].astype(str)

    out = (
        df.groupby(["year_month", "region"] + demographics)
          .size()
          .reset_index(name="cases")
          .sort_values(["year_month", "region"])
          .reset_index(drop=True)
    )
    return out



def aggregate_annual_region(monthly: pd.DataFrame) -> pd.DataFrame:
    tmp = monthly.copy()
    tmp["year"] = tmp["year_month"].str.slice(0, 4)
    annual = (
        tmp.groupby(["year", "region"], as_index=False)["cases"].sum()
           .sort_values(["year", "region"])
           .reset_index(drop=True)
    )
    return annual


# -----------------------------
# Main daily job
# -----------------------------

def run_extraction() -> None:
    meta = load_meta()
    run_info = {
        "timestamp_utc": now_utc_iso(),
        "base_url": BASE_URL,
        "years_attempted": [],
        "downloads": [],
        "skipped": [],
        "errors": [],
        "output_files": [],
    }

    current_year = dt.date.today().year
    years = [current_year - 2, current_year - 1, current_year]
    run_info["years_attempted"] = years

    # Load previous known remote headers to skip downloads
    last_state: Dict[str, dict] = meta.get("last_state", {})

    monthly_parts: List[pd.DataFrame] = []
    demographics_monthly_parts: List[pd.DataFrame] = []

    for year in years:
        filename = FILENAME_TEMPLATE.format(year=year)
        url = f"{BASE_URL}/{filename}"
        local_zip = RAW_DIR / filename

        try:
            status, headers = head_remote(url)
            if status == 404:
                run_info["skipped"].append({"year": year, "reason": "404 not found", "url": url})
                continue
            if status >= 400:
                raise RuntimeError(f"HEAD failed ({status}) for {url}")

            etag = headers.get("etag")
            last_modified = headers.get("last-modified")

            prev = last_state.get(str(year), {})
            unchanged = (
                local_zip.exists()
                and ((etag and prev.get("etag") == etag) or (last_modified and prev.get("last_modified") == last_modified))
            )

            if unchanged:
                run_info["skipped"].append({"year": year, "reason": "unchanged", "etag": etag, "last_modified": last_modified})
            else:
                download(url, local_zip)
                sha = sha256_file(local_zip)
                run_info["downloads"].append({"year": year, "file": str(local_zip), "etag": etag, "last_modified": last_modified, "sha256": sha})

            # Update state
            last_state[str(year)] = {"etag": etag, "last_modified": last_modified, "url": url}

            # Process file (even if unchanged; we want consistent outputs)
            df = read_zipped_csv(local_zip)
            monthly = aggregate_monthly_region(df)
            monthly_parts.append(monthly)
            
            demographics_monthly = aggregate_demographics_monthly_region(df)
            demographics_monthly_parts.append(demographics_monthly)

        except Exception as e:
            run_info["errors"].append({"year": year, "url": url, "error": str(e)})

    # Combine + write outputs
    if monthly_parts:
        combined = pd.concat(monthly_parts, ignore_index=True)
        # Sum duplicates across subsets if any
        combined = combined.groupby(["year_month", "region"], as_index=False)["cases"].sum()
        combined = combined.sort_values(["year_month", "region"]).reset_index(drop=True)

        # Save to SQLite
        try:
            with sqlite3.connect(DB_PATH) as conn:
                combined.to_sql("monthly_region_last3years", conn, if_exists="replace", index=False)
                run_info["output_files"].append(f"sqlite://{DB_PATH}/monthly_region_last3years")
                
                annual = aggregate_annual_region(combined)
                annual.to_sql("annual_region_last3years", conn, if_exists="replace", index=False)
                run_info["output_files"].append(f"sqlite://{DB_PATH}/annual_region_last3years")
                
                if demographics_monthly_parts:
                    combined_demo = pd.concat(demographics_monthly_parts, ignore_index=True)
                    combined_demo = combined_demo.groupby(["year_month", "region", "cs_sexo", "nu_idade_n", "cs_raca"], as_index=False)["cases"].sum()
                    combined_demo = combined_demo.sort_values(["year_month", "region"]).reset_index(drop=True)
                    combined_demo.to_sql("demographics_monthly_region_last3years", conn, if_exists="replace", index=False)
                    run_info["output_files"].append(f"sqlite://{DB_PATH}/demographics_monthly_region_last3years")
        except Exception as e:
            run_info["errors"].append({"error": f"Failed to save to SQLite: {str(e)}"})
    else:
        run_info["errors"].append({"error": "No data processed (all downloads missing/failed?)."})

    meta.setdefault("runs", []).append(run_info)
    meta["last_state"] = last_state
    save_meta(meta)

    print("Done.")
    if run_info["errors"]:
        print("Completed with errors:")
        for err in run_info["errors"]:
            print(" -", err)


if __name__ == "__main__":
    run_extraction()
