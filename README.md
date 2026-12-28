# Campus Energy Intelligence

**AI-Powered Campus Energy Management and Microgrid Simulation Platform**

## Overview

Campus Energy Intelligence is an energy management and microgrid simulation platform developed for a hypothetical university campus.

The platform analyzes synthetic electricity demand and solar generation data, compares renewable energy scenarios, and provides natural-language insights through a locally hosted AI assistant.

## Features

### Energy Management Dashboard
- Campus-wide energy performance overview
- Building-level electricity demand analysis
- Energy consumption visualization

### Solar Analytics
- Solar installation capacity and generation analysis
- Annual solar generation and grid import comparisons
- Solar coverage calculations across multiple scenarios

### AI Energy Assistant
- Natural-language questions about campus energy performance
- Retrieval of simulation data through Python backend services
- Automated comparison of multiple energy scenarios
- AI-generated explanations using a locally hosted Qwen3 model
- Markdown-formatted responses, including tables and lists

## Technology Stack

**Backend**
- Python
- FastAPI
- Pandas
- NumPy
- Pytest

**Frontend**
- React
- TypeScript
- Vite
- Recharts
- React Markdown
- remark-gfm

**AI**
- Ollama
- Qwen3 4B

## Simulation Dataset

The platform uses independently generated synthetic datasets representing a hypothetical university campus.

The solar generation analysis includes three scenarios:

| Scenario | Solar Capacity |
|---|---:|
| S001 | 500 kW |
| S002 | 1,000 kW |
| S003 | 1,500 kW |

All energy figures are derived from the project's simulation dataset.

No actual University of Waterloo operational data is used.

## Project Structure

```text
campus-energy-intelligence/
├── backend/
│   └── app/
│       ├── api/
│       └── services/
├── frontend/
│   └── src/
├── scripts/
├── README.md
└── pyproject.toml
```

## Project Status

Under active development.

Current implementation includes the energy dashboard, solar analytics, scenario comparisons, and a locally hosted AI assistant.