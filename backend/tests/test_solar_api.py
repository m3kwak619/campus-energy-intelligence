"""
Solar API Unit Tests

This module tests the solar installation API endpoints.

Test coverage:
1. Successful solar installation calculation.
2. Invalid request validation.
3. Solar installation assumptions.

Run tests:
    uv run python -m pytest backend/tests/test_solar_api.py -v
"""

from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


def test_solar_calculation_success():
    """Verify that a valid solar installation request succeeds."""

    response = client.post(
        "/api/solar/calculate",
        json={
            "installation_type": "parking_lot",
            "total_area_sqm": 2000,
            "panel_area_sqm": 2,
            "panel_capacity_w": 450,
            "panel_cost_cad": 250,
            "installation_cost_per_kw": 1200,
            "electricity_rate_cad_per_kwh": 0.15,
            "battery_capacity_kwh": 500,
            "battery_cost_per_kwh": 500,
        },
    )

    assert response.status_code == 200

    result = response.json()

    assert result["panel_count"] == 600
    assert result["total_capacity_kw"] == 270
    assert result["battery_capacity_kwh"] == 500
    assert result["estimated_annual_generation_kwh"] > 0
    assert result["total_installation_cost_cad"] == 724000
    assert result["estimated_annual_savings_cad"] > 0
    assert result["simple_payback_period_years"] > 0


def test_solar_calculation_rejects_invalid_area():
    """Verify that a zero installation area is rejected."""

    response = client.post(
        "/api/solar/calculate",
        json={
            "installation_type": "parking_lot",
            "total_area_sqm": 0,
            "panel_area_sqm": 2,
            "panel_capacity_w": 450,
            "panel_cost_cad": 250,
            "installation_cost_per_kw": 1200,
            "electricity_rate_cad_per_kwh": 0.15,
            "battery_capacity_kwh": 500,
            "battery_cost_per_kwh": 500,
        },
    )

    assert response.status_code == 422


def test_solar_assumptions_success():
    """Verify that solar installation assumptions are available."""

    response = client.get("/api/solar/assumptions")

    assert response.status_code == 200

    result = response.json()

    # Extract installation assumptions from the response.
    assumptions = result["assumptions"]

    # Get all supported installation types.
    installation_types = [
        item["installation_type"]
        for item in assumptions
    ]

    # Verify that all expected installation types exist.
    assert "parking_lot" in installation_types
    assert "ground_mounted" in installation_types
    assert "rooftop" in installation_types