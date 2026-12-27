"""
Synthetic Campus Building Data Generator

Generates a hypothetical university campus dataset containing
10 buildings:
    - 5 academic buildings
    - 3 residence halls
    - 1 central library
    - 1 student centre

Each building is assigned a unique ID, building type, floor area,
occupancy capacity, and operating schedule.

Data Source:
    All building information is independently defined synthetic data.
    Building characteristics are illustrative project assumptions,
    not actual University of Waterloo facility data.

Output:
    data/synthetic/campus_buildings.csv

Dependencies:
    - pandas: Creates and exports the building dataset.
    - pathlib: Creates project-relative output paths.
"""

import pandas as pd
from pathlib import Path

# this hypothetical campus has: five academic buildings, three residence halls, one library, and one student centre
buildings = [
    {"building_id": "B001", "building_name": "Academic Hall 1", "building_type": "academic", "floor_area_sqm": 12000, "occupancy_capacity": 800, "operating_schedule": "weekday"},
    {"building_id": "B002", "building_name": "Academic Hall 2", "building_type": "academic", "floor_area_sqm": 15000, "occupancy_capacity": 1000, "operating_schedule": "weekday"},
    {"building_id": "B003", "building_name": "Academic Hall 3", "building_type": "academic", "floor_area_sqm": 10000, "occupancy_capacity": 700, "operating_schedule": "weekday"},
    {"building_id": "B004", "building_name": "Academic Hall 4", "building_type": "academic", "floor_area_sqm": 18000, "occupancy_capacity": 1200, "operating_schedule": "weekday"},
    {"building_id": "B005", "building_name": "Academic Hall 5", "building_type": "academic", "floor_area_sqm": 9000, "occupancy_capacity": 600, "operating_schedule": "weekday"},
    {"building_id": "B006", "building_name": "Residence Hall 1", "building_type": "residence", "floor_area_sqm": 14000, "occupancy_capacity": 900, "operating_schedule": "24/7"},
    {"building_id": "B007", "building_name": "Residence Hall 2", "building_type": "residence", "floor_area_sqm": 16000, "occupancy_capacity": 1100, "operating_schedule": "24/7"},
    {"building_id": "B008", "building_name": "Residence Hall 3", "building_type": "residence", "floor_area_sqm": 11000, "occupancy_capacity": 750, "operating_schedule": "24/7"},
    {"building_id": "B009", "building_name": "Central Library", "building_type": "library", "floor_area_sqm": 8000, "occupancy_capacity": 500, "operating_schedule": "daily"},
    {"building_id": "B010", "building_name": "Student Centre", "building_type": "student_centre", "floor_area_sqm": 7000, "occupancy_capacity": 450, "operating_schedule": "daily"},
]

df = pd.DataFrame(buildings)

output_dir = Path(__file__).resolve().parents[1] / "data" / "synthetic"
output_dir.mkdir(parents=True, exist_ok=True)

output_path = output_dir / "campus_buildings.csv"
df.to_csv(output_path, index=False)

print(f"Created {len(df)} campus buildings data")
print(f"Data saved to {output_path}")
print(df.head())