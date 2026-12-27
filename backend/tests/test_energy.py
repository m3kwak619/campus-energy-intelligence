"""
Tests for the campus energy integration simulation.

Checks energy balance, battery constraints, and generated data integrity.
"""

from pathlib import Path

import numpy as np
import pandas as pd


# Locate the processed simulation output.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "campus_energy.csv"

BATTERY_CAPACITY_KWH = 5000
MAX_CHARGE_KW = 1000
MAX_DISCHARGE_KW = 1000

EXPECTED_ROWS = 105_120
EXPECTED_SCENARIOS = {"S001", "S002", "S003"}


def load_energy_data():
    """Load the integrated energy simulation results."""
    assert DATA_PATH.exists(), (
        f"Simulation output not found: {DATA_PATH}. "
        "Run scripts/integrate_energy.py first."
    )

    return pd.read_csv(DATA_PATH)


def test_output_file_and_record_count():
    """Verify that the output file contains the expected records."""
    df = load_energy_data()

    assert not df.empty
    assert len(df) == EXPECTED_ROWS


def test_expected_scenarios():
    """Verify that all three solar scenarios are included."""
    df = load_energy_data()

    assert set(df["scenario_id"].unique()) == EXPECTED_SCENARIOS


def test_no_missing_values():
    """Ensure that required simulation outputs contain no missing values."""
    df = load_energy_data()

    required_columns = [
        "timestamp",
        "scenario_id",
        "total_demand_kw",
        "solar_generation_kw",
        "solar_used_directly_kw",
        "battery_charge_kw",
        "battery_discharge_kw",
        "state_of_charge_kwh",
        "grid_import_kw",
        "curtailed_energy_kw",
        "solar_coverage_pct",
    ]

    assert df[required_columns].notna().all().all()


def test_no_negative_energy_values():
    """Verify that power and energy values are non-negative."""
    df = load_energy_data()

    non_negative_columns = [
        "total_demand_kw",
        "solar_generation_kw",
        "solar_used_directly_kw",
        "battery_charge_kw",
        "battery_discharge_kw",
        "state_of_charge_kwh",
        "grid_import_kw",
        "curtailed_energy_kw",
    ]

    assert (df[non_negative_columns] >= 0).all().all()


def test_battery_capacity_limit():
    """Ensure battery state of charge stays within its capacity."""
    df = load_energy_data()

    assert (df["state_of_charge_kwh"] <= BATTERY_CAPACITY_KWH + 0.01).all()


def test_battery_power_limits():
    """Ensure battery charging and discharging stay within power limits."""
    df = load_energy_data()

    assert (df["battery_charge_kw"] <= MAX_CHARGE_KW + 0.01).all()
    assert (df["battery_discharge_kw"] <= MAX_DISCHARGE_KW + 0.01).all()


def test_demand_energy_balance():
    """
    Verify that demand is supplied by direct solar, battery discharge,
    or grid electricity.
    """
    df = load_energy_data()

    supplied_power = (
        df["solar_used_directly_kw"]
        + df["battery_discharge_kw"]
        + df["grid_import_kw"]
    )

    assert np.allclose(
        df["total_demand_kw"],
        supplied_power,
        atol=0.01,
    )


def test_solar_energy_balance():
    """
    Verify that solar generation is used directly, stored in the battery,
    or curtailed.
    """
    df = load_energy_data()

    accounted_solar = (
        df["solar_used_directly_kw"]
        + df["battery_charge_kw"]
        + df["curtailed_energy_kw"]
    )

    assert np.allclose(
        df["solar_generation_kw"],
        accounted_solar,
        atol=0.01,
    )


def test_solar_coverage_range():
    """Ensure solar coverage percentages stay between 0 and 100."""
    df = load_energy_data()

    assert (df["solar_coverage_pct"] >= 0).all()
    assert (df["solar_coverage_pct"] <= 100).all()
