import { useState } from "react";
import {
  Calculator,
  CircleDollarSign,
  Clock,
  Leaf,
  LoaderCircle,
  Sun,
  Zap,
} from "lucide-react";

// FastAPI backend address.
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

// Request structure expected by the solar calculation API.
interface SolarRequest {
  installation_type: string;
  total_area_sqm: number;
  panel_area_sqm: number;
  panel_capacity_w: number;
  panel_cost_cad: number;
  installation_cost_per_kw: number;
  electricity_rate_cad_per_kwh: number;
  battery_capacity_kwh: number;
  battery_cost_per_kwh: number;
}

// Calculation results returned by the backend.
interface SolarResult {
  installation_type: string;
  usable_area_sqm: number;
  panel_count: number;
  total_capacity_kw: number;
  estimated_annual_generation_kwh: number;
  battery_capacity_kwh: number;
  battery_charge_kwh: number;
  battery_discharge_kwh: number;
  direct_solar_used_kwh: number;
  grid_import_kwh: number;
  curtailed_solar_kwh: number;
  solar_coverage_pct: number;
  panel_purchase_cost_cad: number;
  installation_cost_cad: number;
  battery_cost_cad: number;
  total_installation_cost_cad: number;
  estimated_annual_savings_cad: number;
  simple_payback_period_years: number | null;
  round_trip_efficiency_pct: number;
}

// Default assumptions for the calculator.
const initialForm: SolarRequest = {
  installation_type: "parking_lot",
  total_area_sqm: 2000,
  panel_area_sqm: 2,
  panel_capacity_w: 450,
  panel_cost_cad: 250,
  installation_cost_per_kw: 1200,
  electricity_rate_cad_per_kwh: 0.15,
  battery_capacity_kwh: 500,
  battery_cost_per_kwh: 500,
};

// Format CAD currency values.
function formatCurrency(value: number): string {
  return new Intl.NumberFormat("en-CA", {
    style: "currency",
    currency: "CAD",
    maximumFractionDigits: 0,
  }).format(value);
}

// Format energy values.
function formatNumber(value: number): string {
  return new Intl.NumberFormat("en-CA", {
    maximumFractionDigits: 0,
  }).format(value);
}

function SolarCalculator() {
  const [form, setForm] = useState<SolarRequest>(initialForm);
  const [result, setResult] = useState<SolarResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Update one form field while preserving the other inputs.
  function updateField(field: keyof SolarRequest, value: string) {
    setForm((previous) => ({
      ...previous,
      [field]:
        field === "installation_type"
          ? value
          : Number(value),
    }));
  }

  // Submit the solar installation assumptions to FastAPI.
  async function calculateSolar(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(
        `${API_BASE_URL}/api/solar/calculate`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify(form),
        },
      );

      const data = await response.json();

      if (!response.ok) {
        const detail = Array.isArray(data.detail)
          ? data.detail.map((item: { msg: string }) => item.msg).join(", ")
          : data.detail;

        throw new Error(detail || "Solar calculation failed.");
      }

      setResult(data);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to calculate solar installation.",
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="solar-calculator">
      <div className="calculator-heading">
        <div>
          <p className="eyebrow">RENEWABLE ENERGY PLANNING</p>
          <h2>Solar Installation Calculator</h2>
          <p>
            Estimate solar capacity, installation costs, energy savings,
            and investment payback.
          </p>
        </div>
        <div className="calculator-heading-icon">
          <Calculator size={25} />
        </div>
      </div>

      <form onSubmit={calculateSolar}>
        <div className="calculator-form-grid">
          <div className="calculator-section">
            <h3><Sun size={17} /> Installation Configuration</h3>

            <label htmlFor="installation_type">Installation Type</label>
            <select
              id="installation_type"
              value={form.installation_type}
              onChange={(event) =>
                updateField("installation_type", event.target.value)
              }
            >
              <option value="parking_lot">Parking Lot</option>
              <option value="rooftop">Rooftop</option>
              <option value="ground_mounted">Ground Mounted</option>
            </select>

            <label htmlFor="total_area_sqm">Available Area (m²)</label>
            <input
              id="total_area_sqm"
              type="number"
              min="1"
              step="any"
              value={form.total_area_sqm}
              onChange={(event) =>
                updateField("total_area_sqm", event.target.value)
              }
              required
            />

            <label htmlFor="panel_area_sqm">Panel Area (m²)</label>
            <input
              id="panel_area_sqm"
              type="number"
              min="0.1"
              step="any"
              value={form.panel_area_sqm}
              onChange={(event) =>
                updateField("panel_area_sqm", event.target.value)
              }
              required
            />

            <label htmlFor="panel_capacity_w">Panel Capacity (W)</label>
            <input
              id="panel_capacity_w"
              type="number"
              min="1"
              step="any"
              value={form.panel_capacity_w}
              onChange={(event) =>
                updateField("panel_capacity_w", event.target.value)
              }
              required
            />
          </div>

          <div className="calculator-section">
            <h3><CircleDollarSign size={17} /> Financial Assumptions</h3>

            <label htmlFor="panel_cost_cad">Cost per Panel (CAD)</label>
            <input
              id="panel_cost_cad"
              type="number"
              min="0"
              step="any"
              value={form.panel_cost_cad}
              onChange={(event) =>
                updateField("panel_cost_cad", event.target.value)
              }
              required
            />

            <label htmlFor="installation_cost_per_kw">
              Installation Cost (CAD/kW)
            </label>
            <input
              id="installation_cost_per_kw"
              type="number"
              min="0"
              step="any"
              value={form.installation_cost_per_kw}
              onChange={(event) =>
                updateField("installation_cost_per_kw", event.target.value)
              }
              required
            />

            <label htmlFor="electricity_rate_cad_per_kwh">
              Electricity Rate (CAD/kWh)
            </label>
            <input
              id="electricity_rate_cad_per_kwh"
              type="number"
              min="0.001"
              step="any"
              value={form.electricity_rate_cad_per_kwh}
              onChange={(event) =>
                updateField("electricity_rate_cad_per_kwh", event.target.value)
              }
              required
            />

            <h3 className="battery-form-heading">
              <Zap size={17} /> Battery Storage
            </h3>

            <label htmlFor="battery_capacity_kwh">
              Battery Capacity (kWh)
            </label>
            <input
              id="battery_capacity_kwh"
              type="number"
              min="0"
              step="any"
              value={form.battery_capacity_kwh}
              onChange={(event) =>
                updateField("battery_capacity_kwh", event.target.value)
              }
              required
            />

            <label htmlFor="battery_cost_per_kwh">
              Battery Cost (CAD/kWh)
            </label>
            <input
              id="battery_cost_per_kwh"
              type="number"
              min="0"
              step="any"
              value={form.battery_cost_per_kwh}
              onChange={(event) =>
                updateField("battery_cost_per_kwh", event.target.value)
              }
              required
            />
          </div>
        </div>

        <button
          type="submit"
          className="calculate-button"
          disabled={loading}
        >
          {loading ? (
            <LoaderCircle className="spinner" size={18} />
          ) : (
            <Calculator size={18} />
          )}
          {loading ? "Calculating..." : "Calculate Solar Installation"}
        </button>
      </form>

      {error && <div className="calculator-error">{error}</div>}

      {result && (
        <div className="calculator-results">
          <div className="results-heading">
            <div>
              <p className="eyebrow">SIMULATION RESULTS</p>
              <h3>Installation Analysis</h3>
            </div>
            <span className="results-status">CALCULATED</span>
          </div>

          <div className="results-grid">
            <div className="result-card">
              <Sun size={20} />
              <span>Solar Capacity</span>
              <strong>{result.total_capacity_kw.toFixed(1)} kW</strong>
            </div>

            <div className="result-card">
              <Zap size={20} />
              <span>Annual Generation</span>
              <strong>{formatNumber(result.estimated_annual_generation_kwh)} kWh</strong>
            </div>

            <div className="result-card">
              <Leaf size={20} />
              <span>Solar Coverage</span>
              <strong>{result.solar_coverage_pct.toFixed(2)}%</strong>
            </div>

            <div className="result-card">
              <Clock size={20} />
              <span>Simple Payback</span>
              <strong>
                {result.simple_payback_period_years == null
                  ? "N/A"
                  : `${result.simple_payback_period_years.toFixed(1)} years`}
              </strong>
            </div>
          </div>

          <div className="results-details">
            <div>
              <span>Available Usable Area</span>
              <strong>{formatNumber(result.usable_area_sqm)} m²</strong>
            </div>
            <div>
              <span>Number of Panels</span>
              <strong>{formatNumber(result.panel_count)}</strong>
            </div>
            <div>
              <span>Battery Capacity</span>
              <strong>{formatNumber(result.battery_capacity_kwh)} kWh</strong>
            </div>
            <div>
              <span>Battery Charge</span>
              <strong>{formatNumber(result.battery_charge_kwh)} kWh</strong>
            </div>
            <div>
              <span>Battery Discharge</span>
              <strong>{formatNumber(result.battery_discharge_kwh)} kWh</strong>
            </div>
            <div>
              <span>Grid Electricity</span>
              <strong>{formatNumber(result.grid_import_kwh)} kWh</strong>
            </div>
            <div>
              <span>Round-trip Efficiency</span>
              <strong>{result.round_trip_efficiency_pct.toFixed(2)}%</strong>
            </div>
            <div>
              <span>Curtailed Solar Energy</span>
              <strong>{formatNumber(result.curtailed_solar_kwh)} kWh</strong>
            </div>
          </div>

          <div className="financial-results">
            <div className="financial-total">
              <span>Total Installation Cost</span>
              <strong>{formatCurrency(result.total_installation_cost_cad)}</strong>
            </div>
            <div>
              <span>Panel Purchase</span>
              <strong>{formatCurrency(result.panel_purchase_cost_cad)}</strong>
            </div>
            <div>
              <span>Installation</span>
              <strong>{formatCurrency(result.installation_cost_cad)}</strong>
            </div>
            <div>
              <span>Battery</span>
              <strong>{formatCurrency(result.battery_cost_cad)}</strong>
            </div>
            <div className="savings-row">
              <span>Estimated Annual Savings</span>
              <strong>{formatCurrency(result.estimated_annual_savings_cad)}</strong>
            </div>
          </div>

          <p className="results-disclaimer">
            Estimates are based on project-defined assumptions and a synthetic
            energy demand profile. Simple payback does not include financing,
            maintenance, degradation, incentives, or equipment replacement.
          </p>
        </div>
      )}
    </section>
  );
}

export default SolarCalculator;