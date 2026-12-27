"""
Generate synthetic electricity demand data for a hypothetical university campus.

- Simulates 10 buildings over the full year of 2027.
- Generates electricity demand at 15-minute intervals.
- Uses building type, floor area, time of day, weekday/weekend,
  and seasonal patterns to estimate electricity demand.
- Adds normally distributed random noise to simulate natural variations.
- Uses a fixed random seed (42) to ensure reproducible results.

Output:
    data/synthetic/building_demand.csv

Note:
    All data is independently generated synthetic data.
    No actual University of Waterloo operational data is used.
"""

import numpy as np
import pandas as pd
from pathlib import Path

# Reproducible synthetic data
rng = np.random.default_rng(42)

project_dir = Path(__file__).resolve().parents[1]
buildings_path = project_dir / "data" / "synthetic" / "campus_buildings.csv"
output_path = project_dir / "data" / "synthetic" / "building_demand.csv"

buildings = pd.read_csv(buildings_path)

# 15-minute intervals throughout 2027, stored in UTC
timestamps = pd.date_range(
    start="2027-01-01 00:00:00",
    end="2028-01-01 00:00:00",
    freq="15min",
    inclusive="left",
    tz="UTC",
)

rows = []

for building in buildings.itertuples(index=False):
    building_type = building.building_type
    floor_area = building.floor_area_sqm
    capacity = building.occupancy_capacity

    for timestamp in timestamps:
        hour = timestamp.hour + timestamp.minute / 60
        weekday = timestamp.weekday() < 5
        day_of_year = timestamp.day_of_year

        # Seasonal heating/cooling variation
        seasonal_factor = 1 + 0.18 * np.cos(
            2 * np.pi * (day_of_year - 15) / 365
        )

        # Building-specific occupancy and demand patterns
        if building_type == "academic":
            operating = weekday and 8 <= hour < 20
            occupancy = 0.65 if operating else 0.05
            daily_factor = 0.75 + 0.35 * np.sin(
                np.pi * (hour - 6) / 16
            ) if operating else 0.35

        elif building_type == "residence":
            occupancy = (
                0.75 + 0.10 * np.sin(2 * np.pi * (hour - 18) / 24)
            )
            daily_factor = (
                0.75
                + 0.25 * np.exp(-((hour - 8) / 2) ** 2)
                + 0.35 * np.exp(-((hour - 20) / 3) ** 2)
            )

        elif building_type == "library":
            operating = 8 <= hour < 23
            occupancy = 0.55 if operating else 0.08
            daily_factor = 0.65 if operating else 0.30

        else:  # student centre
            operating = 7 <= hour < 23
            occupancy = 0.50 if operating else 0.05
            daily_factor = (
                0.55
                + 0.40 * np.exp(-((hour - 12) / 2.5) ** 2)
                + 0.35 * np.exp(-((hour - 18) / 3) ** 2)
            )

        # Weekends have lower activity in non-residential buildings
        if not weekday and building_type != "residence":
            occupancy *= 0.55
            daily_factor *= 0.75

        # Estimate demand using building area and activity
        base_demand = floor_area * 0.035
        noise = rng.normal(1.0, 0.04)

        demand_kw = max(
            0.0,
            base_demand * seasonal_factor * daily_factor * noise
        )

        occupancy_rate = float(np.clip(
            occupancy + rng.normal(0, 0.03), 0, 1
        ))

        rows.append({
            "timestamp": timestamp,
            "building_id": building.building_id,
            "demand_kw": round(demand_kw, 2),
            "occupancy_rate": round(occupancy_rate, 3),
        })

df = pd.DataFrame(rows)

df.to_csv(output_path, index=False)

print(f"Generated {len(df):,} demand records.")
print(f"Saved to: {output_path}")
print(df.head())
print("\nDemand summary:")
print(df["demand_kw"].describe())