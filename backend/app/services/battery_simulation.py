"""
Campus Energy Intelligence - Battery Simulation Service

Purpose:
    Simulate electricity demand, solar generation, and battery storage
    for a hypothetical university campus.

Model workflow:
    1. Load synthetic electricity demand data for 10 buildings.
    2. Aggregate building demand into campus-wide 15-minute intervals.
    3. Load the hourly solar generation profile.
    4. Scale the baseline solar profile to the requested PV capacity.
    5. Simulate battery charging and discharging.
    6. Calculate grid imports, curtailed solar energy, and solar coverage.
    7. Estimate annual electricity cost savings.

Energy management assumptions:
    - Solar generation supplies campus demand first.
    - Excess solar generation charges the battery.
    - Remaining excess solar generation is curtailed.
    - The battery discharges when solar generation is insufficient.
    - Remaining electricity demand is supplied by the grid.
    - Grid electricity is not used to charge the battery.
    - Exporting electricity to the grid is not permitted.

Battery assumptions:
    - Charging efficiency: 95%.
    - Discharging efficiency: 95%.
    - Round-trip efficiency: 90.25%.
    - Maximum charging power: 1,000 kW.
    - Maximum discharging power: 1,000 kW.
    - Initial state of charge: 0 kWh.

Efficiency reference:
    NYSERDA (2024), Energy Storage System Performance Evaluation.
    Reported lithium-ion battery round-trip efficiency ranges from
    77% to 95%, depending on the source and battery chemistry.

    The 95% charging and discharging efficiencies used here are
    illustrative per-stage assumptions. Their combined 90.25%
    round-trip efficiency is within the reported range, but is an
    optimistic modeling assumption rather than a guaranteed
    commercial battery specification.

    NREL (2024), Annual Technology Baseline:
    Uses 85% as a representative battery round-trip efficiency.

Solar assumptions:
    - The existing S002 profile represents a 1,000 kW solar installation.
    - Solar generation is scaled proportionally to the requested capacity.
    - The baseline profile uses an annual yield assumption of
      approximately 1,166 kWh per installed kW.

Data limitations:
    - All campus demand and solar data are independently generated
      synthetic data.
    - Hourly solar generation is treated as constant over four
      15-minute demand intervals.
    - Electricity prices are assumed to be constant throughout the year.
    - Demand charges, fixed charges, export revenue, battery degradation,
      and maintenance costs are excluded.

Output:
    A dictionary containing annual energy and financial performance
    metrics for the requested solar and battery capacities.
"""

from pathlib import Path

import pandas as pd


# ---------------------------------------------------------
# 1. Simulation assumptions
# ---------------------------------------------------------

# Each demand record represents a 15-minute interval.
INTERVAL_HOURS = 0.25

# Battery charging and discharging efficiency.
CHARGE_EFFICIENCY = 0.95
DISCHARGE_EFFICIENCY = 0.95

# Combined efficiency after one complete charge/discharge cycle.
ROUND_TRIP_EFFICIENCY = (
    CHARGE_EFFICIENCY * DISCHARGE_EFFICIENCY
)

# Maximum battery charging and discharging power.
MAX_CHARGE_KW = 1000
MAX_DISCHARGE_KW = 1000

# Baseline solar scenario capacity.
BASELINE_SOLAR_CAPACITY_KW = 1000

# Initial battery state of charge.
INITIAL_SOC_KWH = 0.0


# ---------------------------------------------------------
# 2. Main battery simulation function
# ---------------------------------------------------------

def simulate_battery(
    solar_capacity_kw: float,
    battery_capacity_kwh: float,
    electricity_rate_cad_per_kwh: float,
):
    """
    Simulate annual campus energy management.

    Args:
        solar_capacity_kw:
            Installed solar PV capacity in kW.

        battery_capacity_kwh:
            Battery energy storage capacity in kWh.

        electricity_rate_cad_per_kwh:
            Assumed grid electricity price in CAD/kWh.

    Returns:
        Dictionary containing annual energy and cost metrics.
    """

    # Locate the project root directory.
    project_dir = Path(__file__).resolve().parents[3]

    # Define paths to independently generated synthetic datasets.
    demand_path = (
        project_dir
        / "data"
        / "synthetic"
        / "building_demand.csv"
    )

    solar_path = (
        project_dir
        / "data"
        / "synthetic"
        / "solar_generation.csv"
    )

    # Check that the required datasets are available.
    if not demand_path.exists() or not solar_path.exists():
        raise FileNotFoundError(
            "Required synthetic energy datasets were not found."
        )

    # -----------------------------------------------------
    # 3. Load and aggregate electricity demand
    # -----------------------------------------------------

    demand = pd.read_csv(
        demand_path,
        parse_dates=["timestamp"],
    )

    # Aggregate the electricity demand of all buildings
    # at each 15-minute timestamp.
    campus_demand = (
        demand.groupby("timestamp", as_index=False)
        .agg(
            total_demand_kw=("demand_kw", "sum")
        )
    )

    # Create an hourly timestamp for matching solar data.
    campus_demand["timestamp_hour"] = (
        campus_demand["timestamp"].dt.floor("h")
    )

    # -----------------------------------------------------
    # 4. Load and scale solar generation
    # -----------------------------------------------------

    solar = pd.read_csv(
        solar_path,
        parse_dates=["timestamp"],
    )

    # Use S002 as the baseline 1,000 kW solar profile.
    baseline_solar = solar[
        solar["scenario_id"] == "S002"
    ].copy()

    if baseline_solar.empty:
        raise ValueError(
            "Baseline solar scenario S002 was not found."
        )

    # Scale hourly generation proportionally to the
    # requested installed solar capacity.
    baseline_solar["generation_kw"] = (
        baseline_solar["generation_kw"]
        * solar_capacity_kw
        / BASELINE_SOLAR_CAPACITY_KW
    )

    # Rename the timestamp column for the hourly merge.
    baseline_solar = baseline_solar.rename(
        columns={
            "timestamp": "timestamp_hour"
        }
    )

    # -----------------------------------------------------
    # 5. Match solar generation with campus demand
    # -----------------------------------------------------

    merged = campus_demand.merge(
        baseline_solar[
            ["timestamp_hour", "generation_kw"]
        ],
        on="timestamp_hour",
        how="left",
        validate="many_to_one",
    )

    merged = (
        merged.sort_values("timestamp")
        .reset_index(drop=True)
    )

    # Missing solar values are treated as zero generation.
    merged["generation_kw"] = (
        merged["generation_kw"].fillna(0)
    )

    # -----------------------------------------------------
    # 6. Initialize simulation variables
    # -----------------------------------------------------

    soc = INITIAL_SOC_KWH

    # Accumulate annual energy values in kWh.
    total_demand_kwh = 0.0
    total_solar_kwh = 0.0
    total_direct_solar_kwh = 0.0
    total_battery_charge_kwh = 0.0
    total_battery_discharge_kwh = 0.0
    total_grid_import_kwh = 0.0
    total_curtailed_kwh = 0.0

    # -----------------------------------------------------
    # 7. Simulate battery operation
    # -----------------------------------------------------

    for row in merged.itertuples(index=False):

        demand_kw = row.total_demand_kw
        solar_kw = row.generation_kw

        # Record total demand and solar generation.
        total_demand_kwh += (
            demand_kw * INTERVAL_HOURS
        )

        total_solar_kwh += (
            solar_kw * INTERVAL_HOURS
        )

        # Solar generation supplies campus demand first.
        direct_solar_kw = min(
            demand_kw,
            solar_kw,
        )

        # Calculate remaining solar surplus and demand deficit.
        surplus_kw = solar_kw - direct_solar_kw
        deficit_kw = demand_kw - direct_solar_kw

        # Initialize interval-level battery and grid values.
        charge_kw = 0.0
        battery_discharge_kw = 0.0
        grid_import_kw = 0.0
        curtailed_kw = 0.0

        # -------------------------------------------------
        # 7A. Charge battery using excess solar generation
        # -------------------------------------------------

        if surplus_kw > 0 and battery_capacity_kwh > 0:

            # Calculate the maximum charging power allowed
            # by the remaining available battery capacity.
            available_charge_kw = (
                battery_capacity_kwh - soc
            ) / (
                INTERVAL_HOURS * CHARGE_EFFICIENCY
            )

            # Charging is limited by:
            # 1. Available solar surplus.
            # 2. Maximum battery charging power.
            # 3. Remaining battery storage capacity.
            charge_kw = min(
                surplus_kw,
                MAX_CHARGE_KW,
                max(0.0, available_charge_kw),
            )

            # Update stored energy after charging losses.
            soc += (
                charge_kw
                * INTERVAL_HOURS
                * CHARGE_EFFICIENCY
            )

            # Excess solar generation that cannot be stored
            # is curtailed because grid exports are disabled.
            curtailed_kw = surplus_kw - charge_kw

        else:
            # With no available battery or no solar surplus,
            # all remaining surplus generation is curtailed.
            curtailed_kw = surplus_kw

        # -------------------------------------------------
        # 7B. Discharge battery when solar is insufficient
        # -------------------------------------------------

        if deficit_kw > 0 and battery_capacity_kwh > 0:

            # Calculate the maximum deliverable discharge
            # power based on the current stored energy.
            available_discharge_kw = (
                soc
                * DISCHARGE_EFFICIENCY
                / INTERVAL_HOURS
            )

            # Discharging is limited by:
            # 1. Remaining campus demand.
            # 2. Maximum battery discharge power.
            # 3. Available stored energy.
            battery_discharge_kw = min(
                deficit_kw,
                MAX_DISCHARGE_KW,
                max(0.0, available_discharge_kw),
            )

            # Reduce stored energy after accounting
            # for discharge efficiency losses.
            soc -= (
                battery_discharge_kw
                * INTERVAL_HOURS
                / DISCHARGE_EFFICIENCY
            )

        # -------------------------------------------------
        # 7C. Calculate remaining grid electricity demand
        # -------------------------------------------------

        # Any demand not supplied by direct solar generation
        # or battery discharge must be purchased from the grid.
        grid_import_kw = max(
            0.0,
            deficit_kw - battery_discharge_kw,
        )

        # Keep battery state of charge within physical limits.
        soc = max(
            0.0,
            min(soc, battery_capacity_kwh),
        )

        # -------------------------------------------------
        # 7D. Accumulate interval energy values
        # -------------------------------------------------

        total_direct_solar_kwh += (
            direct_solar_kw * INTERVAL_HOURS
        )

        total_battery_charge_kwh += (
            charge_kw * INTERVAL_HOURS
        )

        total_battery_discharge_kwh += (
            battery_discharge_kw * INTERVAL_HOURS
        )

        total_grid_import_kwh += (
            grid_import_kw * INTERVAL_HOURS
        )

        total_curtailed_kwh += (
            curtailed_kw * INTERVAL_HOURS
        )

    # -----------------------------------------------------
    # 8. Calculate annual energy performance
    # -----------------------------------------------------

    # Solar-served energy includes direct solar use and
    # energy previously stored in the solar-charged battery.
    solar_served_kwh = (
        total_direct_solar_kwh
        + total_battery_discharge_kwh
    )

    # Calculate the percentage of campus demand served
    # by solar energy, including battery discharge.
    solar_coverage_pct = (
        solar_served_kwh / total_demand_kwh * 100
        if total_demand_kwh > 0
        else 0.0
    )

    # Calculate the annual grid electricity cost without PV.
    grid_cost_without_solar = (
        total_demand_kwh
        * electricity_rate_cad_per_kwh
    )

    # Calculate the annual grid electricity cost after
    # solar generation and battery operation.
    grid_cost_with_solar = (
        total_grid_import_kwh
        * electricity_rate_cad_per_kwh
    )

    # Estimated savings represent avoided grid electricity
    # purchases under the assumed constant electricity rate.
    annual_savings = (
        grid_cost_without_solar
        - grid_cost_with_solar
    )

    # -----------------------------------------------------
    # 9. Return simulation results
    # -----------------------------------------------------

    return {
        "solar_capacity_kw": round(
            solar_capacity_kw, 2
        ),
        "battery_capacity_kwh": round(
            battery_capacity_kwh, 2
        ),
        "annual_demand_kwh": round(
            total_demand_kwh, 2
        ),
        "annual_solar_generation_kwh": round(
            total_solar_kwh, 2
        ),
        "direct_solar_used_kwh": round(
            total_direct_solar_kwh, 2
        ),
        "battery_charge_kwh": round(
            total_battery_charge_kwh, 2
        ),
        "battery_discharge_kwh": round(
            total_battery_discharge_kwh, 2
        ),
        "grid_import_kwh": round(
            total_grid_import_kwh, 2
        ),
        "curtailed_solar_kwh": round(
            total_curtailed_kwh, 2
        ),
        "solar_coverage_pct": round(
            solar_coverage_pct, 2
        ),
        "annual_savings_cad": round(
            annual_savings, 2
        ),
        "grid_cost_without_solar_cad": round(
            grid_cost_without_solar, 2
        ),
        "grid_cost_with_solar_cad": round(
            grid_cost_with_solar, 2
        ),
        "charge_efficiency_pct": (
            CHARGE_EFFICIENCY * 100
        ),
        "discharge_efficiency_pct": (
            DISCHARGE_EFFICIENCY * 100
        ),
        "round_trip_efficiency_pct": (
            ROUND_TRIP_EFFICIENCY * 100
        ),
    }