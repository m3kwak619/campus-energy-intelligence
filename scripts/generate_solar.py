"""
Generate hourly synthetic solar PV generation data for a hypothetical
university campus in Ontario.

- Models daylight hours, seasonal changes, and weather variation.
- Compares 500 kW, 1,000 kW, and 1,500 kW solar installations.
- Uses Ontario's average annual PV yield as a reference benchmark.
- Uses a fixed random seed (42) for reproducibility.

Output:
    data/synthetic/solar_generation.csv

Note:
    This is a simplified simulation, not a site-specific PV forecast.
    All generated data is synthetic.

References:
    1. Natural Resources Canada (NRCan).
       Photovoltaic Potential and Solar Resource Maps of Canada.
       https://natural-resources.canada.ca/energy-sources/renewable-energy/photovoltaic-potential-solar-resource-maps-canada

    2. Government of Ontario.
       Solar Energy on Farms.
       https://www.ontario.ca/page/solar-energy-farms
       (Ontario average: 1,166 kWh per kW of installed capacity annually.)

    3. National Renewable Energy Laboratory (NREL).
       PVWatts Calculator - Performance Model.
       https://pvwatts.nlr.gov/docs/help_about.php

    The references inform the simulation assumptions and annual
    generation benchmark. The hourly generation profile is independently
    generated and is not downloaded from these sources.
"""

import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng(42)

project_dir = Path(__file__).resolve().parents[1]
output_path = project_dir / "data" / "synthetic" / "solar_generation.csv"

# Solar installation scenarios
scenarios = [
    {"scenario_id": "S001", "scenario_name": "Low", "installed_capacity_kw": 500},
    {"scenario_id": "S002", "scenario_name": "Medium", "installed_capacity_kw": 1000},
    {"scenario_id": "S003", "scenario_name": "High", "installed_capacity_kw": 1500},
]

# Hourly timestamps for 2027
timestamps = pd.date_range(
    start="2027-01-01 00:00:00",
    end="2028-01-01 00:00:00",
    freq="h",
    inclusive="left",
    tz="UTC",
)

# Convert to Ontario local time for daylight calculations
local_times = timestamps.tz_convert("America/Toronto")

day_of_year = local_times.day_of_year.to_numpy()
hour = (
    local_times.hour.to_numpy()
    + local_times.minute.to_numpy() / 60
)

# Approximate seasonal daylight duration in Ontario
daylight_hours = (
    12 + 4.2 * np.sin(2 * np.pi * (day_of_year - 80) / 365)
)

sunrise = 12.5 - daylight_hours / 2
sunset = 12.5 + daylight_hours / 2

# Calculate the position of each hour within daylight hours
daylight_position = (hour - sunrise) / daylight_hours

# Simplified solar generation curve:
# zero at sunrise and sunset, maximum around solar noon
solar_profile = np.sin(np.pi * np.clip(daylight_position, 0, 1))
solar_profile = np.where(
    (hour >= sunrise) & (hour <= sunset),
    solar_profile,
    0.0,
)

# Daily weather variation (cloud cover and atmospheric conditions)
unique_days = np.unique(day_of_year)
daily_weather = rng.normal(0.78, 0.13, len(unique_days))
daily_weather = np.clip(daily_weather, 0.35, 1.0)

weather_by_hour = daily_weather[day_of_year - 1]

# Combine daylight profile and weather conditions
capacity_factor = solar_profile * weather_by_hour

# Normalize annual yield to the Ontario reference estimate
reference_annual_yield = 1166  # kWh per installed kW per year
annual_yield_per_kw = capacity_factor.sum()

capacity_factor *= reference_annual_yield / annual_yield_per_kw

# Keep capacity factor within physical limits
capacity_factor = np.clip(capacity_factor, 0, 1)

# Generate output for each installation scenario
all_rows = []

for scenario in scenarios:
    generation_kw = capacity_factor * scenario["installed_capacity_kw"]

    scenario_df = pd.DataFrame({
        "timestamp": timestamps,
        "scenario_id": scenario["scenario_id"],
        "generation_kw": np.round(generation_kw, 2),
        "capacity_factor": np.round(capacity_factor, 4),
    })

    all_rows.append(scenario_df)

df = pd.concat(all_rows, ignore_index=True)

output_path.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(output_path, index=False)

print(f"Generated {len(df):,} solar generation records.")
print(f"Saved to: {output_path}")

print("\nAnnual generation by scenario:")
print(
    df.groupby("scenario_id")["generation_kw"]
    .sum()
    .round(0)
    .astype(int)
)

print("\nSample records:")
print(df.head())
