import { useEffect, useState } from "react";
import {
  Activity,
  Bot,
  Cloud,
  Factory,
  LayoutDashboard,
  Leaf,
  LoaderCircle,
  Menu,
  Sun,
  Zap,
} from "lucide-react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import "./App.css";
import SolarCalculator from "./SolarCalculator";
import Assistant from "./Assistant";

// Backend API address.
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

// Types for data returned by the FastAPI backend.
interface EnergySummary {
  scenario_id: string;
  annual_demand_kwh: number;
  annual_solar_generation_kwh: number;
  annual_grid_import_kwh: number;
  solar_coverage_pct: number;
}

interface Scenario {
  scenario_id: string;
  [key: string]: string | number;
}

// Format energy values with thousands separators.
function formatEnergy(value: number): string {
  return new Intl.NumberFormat("en-CA", {
    maximumFractionDigits: 0,
  }).format(value);
}

function App() {
  const [summary, setSummary] = useState<EnergySummary | null>(null);
  const [scenarios, setScenarios] = useState<Scenario[]>([]);
  const [selectedScenario, setSelectedScenario] = useState("S002");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [sidebarOpen, setSidebarOpen] = useState(true);

  // Track which dashboard page is currently selected.
  const [activePage, setActivePage] = useState<
    "overview" | "solar" | "assistant"
  >("overview");

  // Retrieve energy summary and scenario comparison from FastAPI.
  useEffect(() => {
    async function loadDashboard() {
      try {
        setLoading(true);
        setError("");

        const [summaryResponse, comparisonResponse] = await Promise.all([
          fetch(
            `${API_BASE_URL}/api/energy/summary?scenario_id=${selectedScenario}`,
          ),
          fetch(`${API_BASE_URL}/api/energy/compare`),
        ]);

        if (!summaryResponse.ok || !comparisonResponse.ok) {
          throw new Error("The backend returned an unsuccessful response.");
        }

        const summaryData = await summaryResponse.json();
        const comparisonData = await comparisonResponse.json();

        setSummary(summaryData);

        setScenarios(
          Array.isArray(comparisonData)
            ? comparisonData
            : comparisonData.scenarios ?? [],
        );
      } catch {
        setError(
          "Unable to connect to the backend. Make sure the FastAPI server is running.",
        );
      } finally {
        setLoading(false);
      }
    }

    loadDashboard();
  }, [selectedScenario]);

  // Prepare dashboard metric cards.
  const metrics = summary
    ? [
        {
          label: "Annual Electricity Demand",
          value: formatEnergy(summary.annual_demand_kwh),
          unit: "kWh",
          icon: Zap,
          color: "blue",
        },
        {
          label: "Solar Generation",
          value: formatEnergy(summary.annual_solar_generation_kwh),
          unit: "kWh",
          icon: Sun,
          color: "yellow",
        },
        {
          label: "Grid Electricity",
          value: formatEnergy(summary.annual_grid_import_kwh),
          unit: "kWh",
          icon: Factory,
          color: "purple",
        },
        {
          label: "Solar Coverage",
          value: summary.solar_coverage_pct.toFixed(2),
          unit: "%",
          icon: Leaf,
          color: "green",
        },
      ]
    : [];

  return (
    <div
      className={`app-shell ${sidebarOpen ? "" : "sidebar-collapsed"}`}
    >
      {/* Sidebar navigation */}
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <Activity size={23} />
          </div>
          <div>
            <h2>Campus Energy</h2>
            <span>INTELLIGENCE PLATFORM</span>
          </div>
        </div>

        <div className="sidebar-section">
          <p className="sidebar-label">WORKSPACE</p>

          <div
            className={`nav-item ${activePage === "overview" ? "active" : ""}`}
            onClick={() => setActivePage("overview")}
          >
            <LayoutDashboard size={18} />
            <span>Overview</span>
          </div>

          <div
            className={`nav-item ${activePage === "solar" ? "active" : ""}`}
            onClick={() => setActivePage("solar")}
          >
            <Sun size={18} />
            <span>Solar Analytics</span>
          </div>

          <div
            className={`nav-item ${activePage === "assistant" ? "active" : ""}`}
            onClick={() => setActivePage("assistant")}
          >
            <Bot size={18} />
            <span>AI Assistant</span>
          </div>
        </div>

        <div className="sidebar-bottom">
          <div className="system-status">
            <span className="status-dot" />
            <span>Simulation Environment</span>
          </div>
          <p>Version 0.1.0 · 2027 Model</p>
        </div>
      </aside>

      {/* Main dashboard content */}
      <main className="main-content">
        <header className="topbar">
          <div className="breadcrumb">
            <button
              type="button"
              className="menu-toggle"
              onClick={() => setSidebarOpen((previous) => !previous)}
              aria-label={
                sidebarOpen ? "Collapse sidebar" : "Expand sidebar"
              }
              aria-expanded={sidebarOpen}
            >
              <Menu size={18} />
            </button>

            <span>Workspace</span>
            <span className="breadcrumb-divider">/</span>
            <strong>
              {activePage === "overview"
                ? "Overview"
                : activePage === "solar"
                  ? "Solar Analytics"
                  : "AI Assistant"}
            </strong>
          </div>

          <div className="topbar-right">
            <span className="environment-tag">
              <span className="status-dot" />
              SIMULATION
            </span>
            <div className="avatar">CE</div>
          </div>
        </header>

        <div className="dashboard-content">
          {/* Page heading */}
          <section className="page-heading">
            <div>
              <p className="eyebrow">ENERGY MANAGEMENT SYSTEM</p>

              <h1>
                {activePage === "overview"
                  ? "Campus Overview"
                  : activePage === "solar"
                    ? "Solar Analytics"
                    : "AI Assistant"}
              </h1>

              <p className="page-description">
                {activePage === "overview"
                  ? "Monitor energy demand, renewable generation, and campus energy performance."
                  : activePage === "solar"
                    ? "Estimate solar installation capacity, costs, energy savings, and payback periods."
                    : "Ask questions about campus energy performance using natural language."}
              </p>
            </div>

            {activePage === "overview" && (
              <div className="scenario-selector">
                <label htmlFor="scenario">SOLAR SCENARIO</label>
                <select
                  id="scenario"
                  value={selectedScenario}
                  onChange={(event) =>
                    setSelectedScenario(event.target.value)
                  }
                >
                  <option value="S001">500 kW Capacity</option>
                  <option value="S002">1,000 kW Capacity</option>
                  <option value="S003">1,500 kW Capacity</option>
                </select>
              </div>
            )}
          </section>

          {/* Display the selected page. */}
          {activePage === "solar" ? (
            <SolarCalculator />
          ) : activePage === "assistant" ? (
            <Assistant />
          ) : (
            <>
              {error && <div className="error-banner">{error}</div>}

              {loading ? (
                <div className="loading-state">
                  <LoaderCircle className="spinner" size={28} />
                  <p>Loading campus energy data...</p>
                </div>
              ) : (
                <>
                  {/* Annual energy metrics */}
                  <section className="metrics-grid">
                    {metrics.map((metric) => {
                      const Icon = metric.icon;

                      return (
                        <div className="metric-card" key={metric.label}>
                          <div className="metric-top">
                            <span>{metric.label}</span>
                            <div className={`metric-icon ${metric.color}`}>
                              <Icon size={19} />
                            </div>
                          </div>

                          <div className="metric-value">
                            {metric.value}
                            <span>{metric.unit}</span>
                          </div>

                          <p className="metric-caption">
                            Annual simulation result
                          </p>
                        </div>
                      );
                    })}
                  </section>

                  {/* Scenario comparison and energy performance */}
                  <section className="dashboard-grid">
                    <div className="panel chart-panel">
                      <div className="panel-heading">
                        <div>
                          <h3>Scenario Comparison</h3>
                          <p>
                            Annual energy performance across solar capacities
                          </p>
                        </div>
                        <span className="panel-tag">2027</span>
                      </div>

                      {scenarios.length > 0 ? (
                        <div className="chart-container">
                          <ResponsiveContainer width="100%" height="100%">
                            <AreaChart
                              data={scenarios}
                              margin={{
                                top: 10,
                                right: 15,
                                bottom: 10,
                                left: 5,
                              }}
                            >
                              <defs>
                                <linearGradient
                                  id="solarGradient"
                                  x1="0"
                                  y1="0"
                                  x2="0"
                                  y2="1"
                                >
                                  <stop
                                    offset="5%"
                                    stopColor="#36c9a5"
                                    stopOpacity={0.3}
                                  />
                                  <stop
                                    offset="95%"
                                    stopColor="#36c9a5"
                                    stopOpacity={0}
                                  />
                                </linearGradient>
                              </defs>

                              <CartesianGrid
                                stroke="#263448"
                                strokeDasharray="3 3"
                              />

                              <XAxis
                                dataKey="scenario_id"
                                stroke="#8291a8"
                                tickLine={false}
                                axisLine={false}
                              />

                              <YAxis
                                width={85}
                                stroke="#8291a8"
                                tickLine={false}
                                axisLine={false}
                                tick={{ fontSize: 12 }}
                                tickMargin={8}
                                tickFormatter={(value: number) =>
                                  formatEnergy(value)
                                }
                              />

                              <Tooltip
                                contentStyle={{
                                  background: "#172437",
                                  border: "1px solid #34445a",
                                  borderRadius: 10,
                                }}
                                formatter={(value) => [
                                  `${formatEnergy(Number(value))} kWh`,
                                  "Solar Generation",
                                ]}
                              />

                              <Area
                                type="monotone"
                                dataKey="annual_solar_generation_kwh"
                                name="Solar Generation (kWh)"
                                stroke="#36c9a5"
                                fill="url(#solarGradient)"
                                strokeWidth={2}
                              />
                            </AreaChart>
                          </ResponsiveContainer>
                        </div>
                      ) : (
                        <div className="empty-chart">
                          Scenario comparison data is not available.
                        </div>
                      )}
                    </div>

                    <div className="panel performance-panel">
                      <div className="panel-heading">
                        <div>
                          <h3>Energy Performance</h3>
                          <p>Selected scenario contribution</p>
                        </div>
                      </div>

                      <div className="coverage-circle">
                        <div className="coverage-inner">
                          <strong>
                            {summary?.solar_coverage_pct.toFixed(1) ?? "0"}%
                          </strong>
                          <span>Solar Coverage</span>
                        </div>
                      </div>

                      <div className="legend-list">
                        <div>
                          <span className="legend-dot solar-dot" />
                          <span>Solar Energy</span>
                          <strong>
                            {formatEnergy(
                              summary?.annual_solar_generation_kwh ?? 0,
                            )}{" "}
                            kWh
                          </strong>
                        </div>

                        <div>
                          <span className="legend-dot grid-dot" />
                          <span>Grid Electricity</span>
                          <strong>
                            {formatEnergy(
                              summary?.annual_grid_import_kwh ?? 0,
                            )}{" "}
                            kWh
                          </strong>
                        </div>
                      </div>
                    </div>
                  </section>

                  {/* Additional insights and simulation information */}
                  <section className="bottom-grid">
                    <div className="panel insight-panel">
                      <div className="insight-icon">
                        <Leaf size={21} />
                      </div>

                      <div>
                        <h3>Renewable Energy Insights</h3>
                        <p>
                          The selected solar scenario generates{" "}
                          <strong>
                            {formatEnergy(
                              summary?.annual_solar_generation_kwh ?? 0,
                            )}{" "}
                            kWh
                          </strong>{" "}
                          annually. Solar coverage represents the proportion of
                          campus electricity demand supplied by solar energy
                          and battery discharge.
                        </p>
                      </div>
                    </div>

                    <div className="panel environment-panel">
                      <Cloud size={20} />
                      <div>
                        <h3>Simulation Data</h3>
                        <p>
                          Hypothetical campus · Synthetic dataset · 2027
                        </p>
                      </div>
                    </div>
                  </section>
                </>
              )}
            </>
          )}

          {/* Footer */}
          <footer className="footer">
            <span>Campus Energy Intelligence</span>
            <span>
              Independent simulation · Not actual campus operating data
            </span>
          </footer>
        </div>
      </main>
    </div>
  );
}

export default App;
