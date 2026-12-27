"""
Integrate campus electricity demand, solar generation, and battery storage.

- Aggregates demand from 10 hypothetical campus buildings.
- Compares three solar installation scenarios.
- Simulates battery charging and discharging at 15-minute intervals.
- Calculates grid imports and curtailed solar energy.
- Assumes grid exports are not permitted.

Output:
    data/processed/campus_energy.csv

Note:
    All input data is synthetic.
    Battery specifications are illustrative assumptions, not actual
    campus equipment specifications.
"""

import pandas as pd
from pathlib import Path

# Project paths
project_dir = Path(__file__).resolve().parents[1]

demand_path = project_dir / "data" / "synthetic" / "building_demand.csv"
solar_path = project_dir / "data" / "synthetic" / "solar_generation.csv"
output_path = project_dir / "data" / "processed" / "campus_energy.csv"

# Battery assumptions (adjustable for future scenario analysis)
BATTERY_CAPACITY_KWH = 5000
MAX_CHARGE_KW = 1000
MAX_DISCHARGE_KW = 1000
CHARGE_EFFICIENCY = 0.95
DISCHARGE_EFFICIENCY = 0.95
INITIAL_SOC_KWH = 0

INTERVAL_HOURS = 0.25  # 15 minutes


# 1. Load and aggregate building demand
# Sum the electricity demand of all buildings at each timestamp.
demand = pd.read_csv(demand_path, parse_dates=["timestamp"])

campus_demand = (
    demand.groupby("timestamp", as_index=False)
    .agg(total_demand_kw=("demand_kw", "sum"))
)

# Match each 15-minute demand record with its corresponding solar hour.
campus_demand["timestamp_hour"] = campus_demand["timestamp"].dt.floor("h")


# 2. Load solar generation scenarios
solar = pd.read_csv(solar_path, parse_dates=["timestamp"])

solar = solar.rename(columns={"timestamp": "timestamp_hour"})


# 3. Simulate each solar scenario and battery operation
all_results = []

for scenario_id, scenario_solar in solar.groupby("scenario_id"):

    # Match hourly solar generation to 15-minute demand intervals.
    # Each hourly solar value is treated as constant across four intervals.
    merged = campus_demand.merge(
        scenario_solar[["timestamp_hour", "generation_kw"]],
        on="timestamp_hour",
        how="left",
        validate="many_to_one",
    )

    merged = merged.sort_values("timestamp").reset_index(drop=True)

    soc = INITIAL_SOC_KWH
    results = []

    for row in merged.itertuples(index=False):

        demand_kw = row.total_demand_kw
        solar_kw = row.generation_kw

        battery_charge_kw = 0.0
        battery_discharge_kw = 0.0
        grid_import_kw = 0.0
        curtailed_energy_kw = 0.0

        # Solar generation first supplies current campus demand.
        solar_used_directly_kw = min(demand_kw, solar_kw)

        surplus_kw = solar_kw - solar_used_directly_kw
        deficit_kw = demand_kw - solar_used_directly_kw

        # 4. Charge the battery when solar generation exceeds demand.
        if surplus_kw > 0:

            available_charge_kw = (
                BATTERY_CAPACITY_KWH - soc
            ) / (INTERVAL_HOURS * CHARGE_EFFICIENCY)

            battery_charge_kw = min(
                surplus_kw,
                MAX_CHARGE_KW,
                available_charge_kw,
            )

            soc += (
                battery_charge_kw
                * INTERVAL_HOURS
                * CHARGE_EFFICIENCY
            )

            # Remaining solar energy cannot be exported or stored.
            curtailed_energy_kw = surplus_kw - battery_charge_kw

        # 5. Discharge the battery when campus demand exceeds solar.
        elif deficit_kw > 0:

            available_discharge_kw = (
                soc * DISCHARGE_EFFICIENCY / INTERVAL_HOURS
            )

            battery_discharge_kw = min(
                deficit_kw,
                MAX_DISCHARGE_KW,
                available_discharge_kw,
            )

            soc -= (
                battery_discharge_kw
                * INTERVAL_HOURS
                / DISCHARGE_EFFICIENCY
            )

            # Purchase any remaining electricity from the grid.
            grid_import_kw = deficit_kw - battery_discharge_kw

        soc = max(0.0, min(soc, BATTERY_CAPACITY_KWH))

        # Calculate the share of demand supplied by solar,
        # including solar energy previously stored in the battery.
        solar_coverage_pct = (
            (solar_used_directly_kw + battery_discharge_kw)
            / demand_kw * 100
            if demand_kw > 0 else 0
        )

        results.append({
            "timestamp": row.timestamp,
            "scenario_id": scenario_id,
            "total_demand_kw": demand_kw,
            "solar_generation_kw": solar_kw,
            "solar_used_directly_kw": solar_used_directly_kw,
            "battery_charge_kw": battery_charge_kw,
            "battery_discharge_kw": battery_discharge_kw,
            "state_of_charge_kwh": soc,
            "grid_import_kw": grid_import_kw,
            "curtailed_energy_kw": curtailed_energy_kw,
            "solar_coverage_pct": solar_coverage_pct,
        })

    all_results.append(pd.DataFrame(results))


# 6. Save integrated energy results
final_df = pd.concat(all_results, ignore_index=True)

output_path.parent.mkdir(parents=True, exist_ok=True)
final_df.to_csv(output_path, index=False)

# 7. Display annual performance by solar scenario
summary = final_df.groupby("scenario_id").agg(
    annual_demand_kwh=("total_demand_kw", lambda x: x.sum() * INTERVAL_HOURS),
    annual_solar_kwh=("solar_generation_kw", lambda x: x.sum() * INTERVAL_HOURS),
    annual_grid_import_kwh=("grid_import_kw", lambda x: x.sum() * INTERVAL_HOURS),
    annual_curtailed_kwh=("curtailed_energy_kw", lambda x: x.sum() * INTERVAL_HOURS),
    average_solar_coverage_pct=("solar_coverage_pct", "mean"),
)

print(f"Generated {len(final_df):,} integrated energy records.")
print(f"Saved to: {output_path}")

print("\nAnnual energy summary:")
print(summary.round(2))

print("\nSample records:")
print(final_df.head())
