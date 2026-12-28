# Campus Energy Intelligence

**AI-Powered Campus Energy Management and Microgrid Simulation Platform**

## Overview

Campus Energy Intelligence is an energy management and microgrid simulation platform developed for a hypothetical university campus.

The platform analyzes synthetic electricity demand and solar generation data, compares renewable energy scenarios, and provides natural-language insights through an AI assistant.

The application uses a Python-based backend for energy calculations and simulation data retrieval, while AI-generated explanations are powered by OpenRouter in the cloud deployment and Ollama for local development.

## Live Demo

- **Frontend:** https://campus-energy-intelligence-kappa.vercel.app
- **Backend API:** https://campus-energy-intelligence-api.onrender.com
- **API Documentation:** https://campus-energy-intelligence-api.onrender.com/docs

**Deployment Note:** The backend is hosted on Render's free tier and may take approximately 50 seconds to respond after periods of inactivity due to service spin-down.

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
- Natural-language questions about energy management and campus energy performance
- Retrieval of simulation data through Python backend services
- Automated comparison of multiple energy scenarios
- AI-generated explanations based on retrieved simulation data
- Markdown-formatted responses, including tables and lists
- OpenRouter integration for cloud-based AI responses
- Local Ollama integration for development environments without an OpenRouter API key

## Technology Stack

### Backend
- Python
- FastAPI
- Pandas
- NumPy
- Pytest

### Frontend
- React
- TypeScript
- Vite
- Recharts
- React Markdown
- remark-gfm

### AI
- OpenRouter API (`openrouter/free`) for cloud-based inference
- Ollama for local inference
- Qwen3 4B for local development

### Deployment
- Vercel (Frontend)
- Render (Backend)
- GitHub (Version Control)

## AI Assistant Architecture

The AI assistant uses a retrieval-first approach to provide insights based on the campus simulation data.

1. **Question Classification:** Incoming questions are classified into general knowledge, individual scenario, or scenario comparison queries.
2. **Data Retrieval:** Python backend services retrieve the relevant simulation metrics and scenario data.
3. **AI Response Generation:** The retrieved information is passed to the configured AI model to generate natural-language explanations.
4. **Response Formatting:** Responses are processed and returned in a Markdown-compatible format.

For cloud deployment, the backend uses the OpenRouter API with the `openrouter/free` model router. For local development, the application falls back to Ollama when an OpenRouter API key is not configured.

The OpenRouter API key is configured through the backend environment variable `OPENROUTER_API_KEY` and is not exposed in frontend code.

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
│   ├── app/
│   │   ├── api/
│   │   └── services/
│   └── tests/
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

The application is deployed with a functional energy management dashboard, solar analytics, scenario comparisons, interactive solar calculator, and AI-powered assistant.

The backend API and frontend are deployed independently, with the frontend communicating with the FastAPI backend through API requests.