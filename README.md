# Campus Energy Intelligence

**AI-Powered Campus Energy Management and Microgrid Simulation Platform**

## Overview

Campus Energy Intelligence is an energy management and microgrid simulation platform developed for a hypothetical university campus.

The platform analyzes synthetic electricity demand and solar generation data, compares renewable energy scenarios, and provides natural-language insights through an AI assistant powered by a locally hosted Qwen3 model.

## Live Demo

- **Frontend:** https://campus-energy-intelligence-kappa.vercel.app
- **Backend API:** https://campus-energy-intelligence-api.onrender.com
- **API Documentation:** https://campus-energy-intelligence-api.onrender.com/docs

Note: The backend is hosted on Render's free tier and may take approximately 50 seconds to respond after periods of inactivity.

The AI assistant currently depends on a locally hosted Ollama model and requires additional configuration to operate in the cloud deployment environment.

## Features

### Energy Management Dashboard
- Campus-wide energy performance overview
- Annual electricity demand and grid consumption metrics
- Solar generation and coverage indicators

### Solar Analytics
- Solar installation capacity and generation analysis
- Annual solar generation and grid import comparisons
- Solar coverage calculations across multiple scenarios
- Interactive solar installation calculator for estimating system capacity, energy generation, installation costs, and payback period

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

**Deployment**
- Vercel (Frontend)
- Render (Backend)
- GitHub (Version Control)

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
├── data/
│   ├── processed/
│   └── synthetic/
├── frontend/
│   └── src/
├── scripts/
├── README.md
└── pyproject.toml
```

## Project Status

The application is deployed with a functional energy dashboard, solar analytics, scenario comparisons, and a collapsible navigation sidebar.

The AI assistant is implemented for local use with Ollama. Cloud deployment of the AI functionality remains subject to additional model-hosting configuration.