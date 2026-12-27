"""
Battery Simulation Unit Tests

This module validates the battery energy storage simulation
used in the Campus Energy Intelligence project.

Test coverage:
1. Required simulation output metrics.
2. Electrical demand energy balance.
3. Solar generation energy balance.
4. Battery charging and discharging efficiency.
5. Battery operation when excess solar energy is available.
6. Zero-capacity battery behavior.
7. Grid electricity import reduction from battery storage.

Run tests:
    uv run python -m pytest backend/tests/test_battery_simulation.py -v

Note:
    These tests validate the simulation logic using synthetic
    campus energy demand and solar generation datasets.
"""

import pytest

from backend.app.services.battery_simulation import simulate_battery


def test_simulation_returns_expected_metrics():
    """Verify that the simulation returns all required output metrics."""
    result = simulate_battery(5000, 500, 0.15)

    expected_keys = [
        "solar_capacity_kw",
        "battery_capacity_kwh",
        "annual_demand_kwh",
        "annual_solar_generation_kwh",
        "direct_solar_used_kwh",
        "battery_charge_kwh",
        "battery_discharge_kwh",
        "grid_import_kwh",
        "curtailed_solar_kwh",
        "solar_coverage_pct",
        "annual_savings_cad",
    ]

    for key in expected_keys:
        assert key in result


def test_energy_demand_balance():
    """Verify that electricity demand is met by solar, battery, and grid supply."""
    result = simulate_battery(5000, 500, 0.15)

    supplied_energy = (
        result["direct_solar_used_kwh"]
        + result["battery_discharge_kwh"]
        + result["grid_import_kwh"]
    )

    assert supplied_energy == pytest.approx(
        result["annual_demand_kwh"], abs=0.1
    )


def test_solar_generation_balance():
    """Verify that solar generation is accounted for across all energy flows."""
    result = simulate_battery(5000, 500, 0.15)

    accounted_solar = (
        result["direct_solar_used_kwh"]
        + result["battery_charge_kwh"]
        + result["curtailed_solar_kwh"]
    )

    assert accounted_solar == pytest.approx(
        result["annual_solar_generation_kwh"], abs=0.1
    )


def test_battery_efficiency():
    """Verify that charging and discharging efficiencies account for energy losses."""
    result = simulate_battery(5000, 500, 0.15)

    expected_discharge = (
        result["battery_charge_kwh"] * 0.95 * 0.95
    )

    assert result["battery_discharge_kwh"] == pytest.approx(
        expected_discharge, abs=0.1
    )


def test_battery_is_used_when_surplus_solar_exists():
    """Verify that the battery charges and discharges when excess solar energy is available."""
    result = simulate_battery(5000, 500, 0.15)

    assert result["battery_charge_kwh"] > 0
    assert result["battery_discharge_kwh"] > 0


def test_zero_capacity_battery_does_not_charge():
    """Verify that a battery with zero capacity does not charge or discharge."""
    result = simulate_battery(5000, 0, 0.15)

    assert result["battery_charge_kwh"] == 0
    assert result["battery_discharge_kwh"] == 0


def test_battery_reduces_grid_import():
    """Verify that battery storage reduces grid electricity imports."""
    without_battery = simulate_battery(5000, 0, 0.15)
    with_battery = simulate_battery(5000, 500, 0.15)

    assert (
        with_battery["grid_import_kwh"]
        < without_battery["grid_import_kwh"]
    )