import os
import pandas as pd
from pathlib import Path
from typing import List, Dict, Any
from fastapi import HTTPException

# Match the paths used by the extraction script
DATA_DIR = Path("data")
PROC_DIR = DATA_DIR / "processed"

MONTHLY_FILE = PROC_DIR / "mpox_confirmed_monthly_region_last3years.csv"
ANNUAL_FILE = PROC_DIR / "mpox_confirmed_annual_region_last3years.csv"
DEMOGRAPHICS_MONTHLY_FILE = PROC_DIR / "mpox_confirmed_demographics_monthly_region_last3years.csv"

def get_monthly_data(
    region: str | None = None,
    start_period: str | None = None,
    end_period: str | None = None
) -> List[Dict[str, Any]]:
    """Reads the monthly aggregated data with optional filtering."""
    if not MONTHLY_FILE.exists():
        raise HTTPException(status_code=404, detail="Monthly data file not found.")
    
    try:
        df = pd.read_csv(MONTHLY_FILE)
        
        # Apply filters
        if region:
            df = df[df['region'].str.lower() == region.lower()]
        if start_period:
            df = df[df['year_month'] >= start_period]
        if end_period:
            df = df[df['year_month'] <= end_period]
            
        return df.to_dict(orient="records")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading monthly data: {str(e)}")

def get_annual_data(
    region: str | None = None,
    start_year: str | None = None,
    end_year: str | None = None
) -> List[Dict[str, Any]]:
    """Reads the annual aggregated data with optional filtering."""
    if not ANNUAL_FILE.exists():
        raise HTTPException(status_code=404, detail="Annual data file not found.")
    
    try:
        df = pd.read_csv(ANNUAL_FILE)
        
        # Ensure year is processed as string for comparison symmetry
        df['year'] = df['year'].astype(str)
        
        # Apply filters
        if region:
            df = df[df['region'].str.lower() == region.lower()]
        if start_year:
            df = df[df['year'] >= str(start_year)]
        if end_year:
            df = df[df['year'] <= str(end_year)]
            
        return df.to_dict(orient="records")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading annual data: {str(e)}")

def get_demographics_monthly_data(
    region: str | None = None,
    start_period: str | None = None,
    end_period: str | None = None
) -> List[Dict[str, Any]]:
    """Reads the demographic monthly aggregated data with optional filtering."""
    if not DEMOGRAPHICS_MONTHLY_FILE.exists():
        raise HTTPException(status_code=404, detail="Demographics monthly data file not found.")
    
    try:
        df = pd.read_csv(DEMOGRAPHICS_MONTHLY_FILE)
        
        # Apply filters
        if region:
            df = df[df['region'].str.lower() == region.lower()]
        if start_period:
            df = df[df['year_month'] >= start_period]
        if end_period:
            df = df[df['year_month'] <= end_period]
            
        return df.to_dict(orient="records")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading demographics monthly data: {str(e)}")
