import os
import pandas as pd
import sqlite3
from pathlib import Path
from typing import List, Dict, Any
from fastapi import HTTPException

# Match the paths used by the extraction script
DATA_DIR = Path("data")
DB_PATH = DATA_DIR / "mpox.db"

def get_monthly_data(
    region: str | None = None,
    start_period: str | None = None,
    end_period: str | None = None
) -> List[Dict[str, Any]]:
    """Reads the monthly aggregated data with optional filtering."""
    if not DB_PATH.exists():
        raise HTTPException(status_code=404, detail="Database file not found.")
    
    try:
        with sqlite3.connect(DB_PATH) as conn:
            query = "SELECT * FROM monthly_region_last3years WHERE 1=1"
            params = []
            if region:
                query += " AND LOWER(region) = ?"
                params.append(region.lower())
            if start_period:
                query += " AND year_month >= ?"
                params.append(start_period)
            if end_period:
                query += " AND year_month <= ?"
                params.append(end_period)
                
            df = pd.read_sql_query(query, conn, params=params)
        return df.to_dict(orient="records")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading monthly data: {str(e)}")

def get_annual_data(
    region: str | None = None,
    start_year: str | None = None,
    end_year: str | None = None
) -> List[Dict[str, Any]]:
    """Reads the annual aggregated data with optional filtering."""
    if not DB_PATH.exists():
        raise HTTPException(status_code=404, detail="Database file not found.")
    
    try:
        with sqlite3.connect(DB_PATH) as conn:
            query = "SELECT * FROM annual_region_last3years WHERE 1=1"
            params = []
            if region:
                query += " AND LOWER(region) = ?"
                params.append(region.lower())
            if start_year:
                query += " AND year >= ?"
                params.append(str(start_year))
            if end_year:
                query += " AND year <= ?"
                params.append(str(end_year))
                
            df = pd.read_sql_query(query, conn, params=params)
        return df.to_dict(orient="records")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading annual data: {str(e)}")

def get_demographics_monthly_data(
    region: str | None = None,
    start_period: str | None = None,
    end_period: str | None = None
) -> List[Dict[str, Any]]:
    """Reads the demographic monthly aggregated data with optional filtering."""
    if not DB_PATH.exists():
        raise HTTPException(status_code=404, detail="Database file not found.")
    
    try:
        with sqlite3.connect(DB_PATH) as conn:
            query = "SELECT * FROM demographics_monthly_region_last3years WHERE 1=1"
            params = []
            if region:
                query += " AND LOWER(region) = ?"
                params.append(region.lower())
            if start_period:
                query += " AND year_month >= ?"
                params.append(start_period)
            if end_period:
                query += " AND year_month <= ?"
                params.append(end_period)
                
            df = pd.read_sql_query(query, conn, params=params)
        return df.to_dict(orient="records")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading demographics monthly data: {str(e)}")
