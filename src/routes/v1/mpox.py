from fastapi import APIRouter, Query
from typing import List, Dict, Any, Optional
from src.services import data_service

router = APIRouter()

@router.get("/monthly", summary="Get monthly mpox data by region")
async def get_monthly_mpox_data(
    region: Optional[str] = Query(None, description="Filter by exact region name, e.g., 'Sudeste'"),
    start_period: Optional[str] = Query(None, description="Start period in YYYY-MM format"),
    end_period: Optional[str] = Query(None, description="End period in YYYY-MM format")
) -> List[Dict[str, Any]]:
    """
    Returns the monthly aggregated mpox data by region over the last 3 years, with optional filtering.
    """
    return data_service.get_monthly_data(region, start_period, end_period)

@router.get("/annual", summary="Get annual mpox data by region")
async def get_annual_mpox_data(
    region: Optional[str] = Query(None, description="Filter by exact region name, e.g., 'Sul'"),
    start_year: Optional[str] = Query(None, description="Start year in YYYY format"),
    end_year: Optional[str] = Query(None, description="End year in YYYY format")
) -> List[Dict[str, Any]]:
    """
    Returns the annual aggregated mpox data by region over the last 3 years, with optional filtering.
    """
    return data_service.get_annual_data(region, start_year, end_year)

@router.get("/demographics/monthly", summary="Get monthly mpox demographic data by region")
async def get_demographics_monthly_mpox_data(
    region: Optional[str] = Query(None, description="Filter by exact region name, e.g., 'Sudeste'"),
    start_period: Optional[str] = Query(None, description="Start period in YYYY-MM format"),
    end_period: Optional[str] = Query(None, description="End period in YYYY-MM format")
) -> List[Dict[str, Any]]:
    """
    Returns the monthly aggregated mpox demographic data by region over the last 3 years, with optional filtering.
    """
    return data_service.get_demographics_monthly_data(region, start_period, end_period)
