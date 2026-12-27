"""
Solar Installation API

This module provides endpoints for estimating solar installation
requirements, battery storage operations, installation costs,
and potential electricity bill savings.

The calculations use:
- Synthetic campus electricity demand data.
- Synthetic solar generation profiles.
- Assumed installation area utilization factors.
- A battery energy storage simulation.

Financial estimates are simplified modeling results, not
professional engineering or investment assessments.
"""

from math import floor

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.app.services.battery_simulation import simulate_battery


router = APIRouter(prefix="/api/solar", tags=["Solar"])


# Initial usable-area assumptions for different installation types.
# These are modeling assumptions, not universal engineering standards.
INSTALLATION_FACTORS = {
    "parking_lot": 0.60,
    "ground_mounted": 0.25,
    "rooftop": 0.50,
}

# Approximate Ontario annual solar energy yield.
# This is a modeling assumption, not a site-specific prediction.
ANNUAL_SOLAR_YIELD_KWH_PER_KW = 1166


class SolarInstallationRequest(BaseModel):
    """Input parameters for solar installation and battery calculations."""

    installation_type: str

    total_area_sqm: float = Field(gt=0)
    panel_area_sqm: float = Field(default=2.0, gt=0)
    panel_capacity_w: float = Field(default=450, gt=0)

    panel_cost_cad: float = Field(ge=0)
    installation_cost_per_kw: float = Field(ge=0)
    electricity_rate_cad_per_kwh: float = Field(gt=0)

    battery_capacity_kwh: float = Field(default=0, ge=0)
    battery_cost_per_kwh: float = Field(default=500, ge=0)


@router.get("/assumptions")
def get_installation_assumptions():
    """Return installation types and their assumed usable-area factors."""

    return {
        "assumptions": [
            {
                "installation_type": installation_type,
                "usable_area_factor": factor,
                "usable_area_percent": factor * 100,
            }
            for installation_type, factor in INSTALLATION_FACTORS.items()
        ]
    }


@router.post("/calculate")
def calculate_solar_installation(request: SolarInstallationRequest):
    """
    Estimate solar installation requirements, battery operation,
    initial costs, annual electricity savings, and simple payback.
    """

    # Normalize the installation type before validating it.
    installation_type = request.installation_type.lower()

    if installation_type not in INSTALLATION_FACTORS:
        raise HTTPException(
            status_code=400,
            detail=(
                "Invalid installation type. Choose parking_lot, "
                "ground_mounted, or rooftop."
            ),
        )

    # Calculate the usable installation area.
    usable_area_factor = INSTALLATION_FACTORS[installation_type]

    usable_area_sqm = (
        request.total_area_sqm * usable_area_factor
    )

    # Calculate the maximum whole number of panels that can fit.
    panel_count = floor(
        usable_area_sqm / request.panel_area_sqm
    )

    # Convert the total installed panel capacity from watts to kW.
    total_capacity_kw = (
        panel_count * request.panel_capacity_w / 1000
    )

    # Estimate annual solar generation using the assumed annual yield.
    estimated_annual_generation = (
        total_capacity_kw * ANNUAL_SOLAR_YIELD_KWH_PER_KW
    )

    # Calculate solar panel purchase costs.
    panel_purchase_cost = (
        panel_count * request.panel_cost_cad
    )

    # Estimate installation costs based on installed capacity.
    installation_cost = (
        total_capacity_kw * request.installation_cost_per_kw
    )

    # Calculate battery purchase costs.
    battery_cost = (
        request.battery_capacity_kwh
        * request.battery_cost_per_kwh
    )

    # Calculate the total initial investment.
    total_installation_cost = (
        panel_purchase_cost
        + installation_cost
        + battery_cost
    )

    # Run the time-based energy simulation.
    # This evaluates solar generation against synthetic campus demand
    # and simulates battery charging and discharging.
    try:
        energy_simulation = simulate_battery(
            solar_capacity_kw=total_capacity_kw,
            battery_capacity_kwh=request.battery_capacity_kwh,
            electricity_rate_cad_per_kwh=(
                request.electricity_rate_cad_per_kwh
            ),
        )
    except (ValueError, FileNotFoundError) as error:
        raise HTTPException(
            status_code=500,
            detail=f"Energy simulation failed: {error}",
        ) from error

    # Use the simulated reduction in grid electricity costs.
    # This replaces the previous simplified calculation that assumed
    # every unit of generated solar energy was consumed immediately.
    annual_savings = energy_simulation["annual_savings_cad"]

    # Estimate simple payback using total initial investment.
    payback_period_years = (
        total_installation_cost / annual_savings
        if annual_savings > 0
        else None
    )

    return {
        # Installation configuration.
        "installation_type": installation_type,
        "total_area_sqm": request.total_area_sqm,
        "usable_area_factor": usable_area_factor,
        "usable_area_percent": usable_area_factor * 100,
        "usable_area_sqm": round(usable_area_sqm, 2),

        # Solar panel specifications.
        "panel_area_sqm": request.panel_area_sqm,
        "panel_count": panel_count,
        "panel_capacity_w": request.panel_capacity_w,
        "total_capacity_kw": round(total_capacity_kw, 2),

        # Solar generation estimates.
        "estimated_annual_generation_kwh": round(
            energy_simulation["annual_solar_generation_kwh"], 2
        ),

        # Battery and energy flow simulation results.
        "battery_capacity_kwh": request.battery_capacity_kwh,
        "battery_charge_kwh": round(
            energy_simulation["battery_charge_kwh"], 2
        ),
        "battery_discharge_kwh": round(
            energy_simulation["battery_discharge_kwh"], 2
        ),
        "direct_solar_used_kwh": round(
            energy_simulation["direct_solar_used_kwh"], 2
        ),
        "grid_import_kwh": round(
            energy_simulation["grid_import_kwh"], 2
        ),
        "curtailed_solar_kwh": round(
            energy_simulation["curtailed_solar_kwh"], 2
        ),
        "solar_coverage_pct": round(
            energy_simulation["solar_coverage_pct"], 2
        ),

        # Installation cost estimates.
        "panel_purchase_cost_cad": round(
            panel_purchase_cost, 2
        ),
        "installation_cost_cad": round(
            installation_cost, 2
        ),
        "battery_cost_cad": round(battery_cost, 2),
        "total_installation_cost_cad": round(
            total_installation_cost, 2
        ),

        # Simulated financial results.
        "electricity_rate_cad_per_kwh": (
            request.electricity_rate_cad_per_kwh
        ),
        "grid_cost_without_solar_cad": round(
            energy_simulation["grid_cost_without_solar_cad"], 2
        ),
        "grid_cost_with_solar_cad": round(
            energy_simulation["grid_cost_with_solar_cad"], 2
        ),
        "estimated_annual_savings_cad": round(
            annual_savings, 2
        ),
        "simple_payback_period_years": (
            round(payback_period_years, 2)
            if payback_period_years is not None
            else None
        ),

        # Modeling assumptions.
        "annual_solar_yield_kwh_per_kw": (
            ANNUAL_SOLAR_YIELD_KWH_PER_KW
        ),
        "charge_efficiency_pct": (
            energy_simulation["charge_efficiency_pct"]
        ),
        "discharge_efficiency_pct": (
            energy_simulation["discharge_efficiency_pct"]
        ),
        "round_trip_efficiency_pct": (
            energy_simulation["round_trip_efficiency_pct"]
        ),
    }