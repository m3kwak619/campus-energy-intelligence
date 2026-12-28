# Campus Energy Intelligence – Frontend

The frontend of Campus Energy Intelligence, an AI-powered campus energy management and microgrid simulation platform.

Built with React and TypeScript, the application provides an interactive interface for exploring campus energy performance, analyzing solar generation scenarios, and interacting with an AI assistant through the FastAPI backend.

## Features

### Energy Dashboard
- Campus-wide energy performance overview
- Annual electricity demand and grid consumption metrics
- Building-level electricity demand visualization
- Energy consumption analysis

### Solar Analytics
- Solar generation and installation capacity analysis
- Comparison of multiple solar deployment scenarios
- Solar coverage and grid import visualization
- Interactive solar installation calculator

### AI Energy Assistant
- Natural-language interaction with campus energy data
- AI-generated explanations of energy performance
- Automated scenario comparisons
- Markdown-formatted responses, including tables and lists

## Technology Stack

- React
- TypeScript
- Vite
- Recharts
- React Markdown
- remark-gfm
- Lucide React

## Getting Started

### 1. Install dependencies

```bash
npm install
```

### 2. Start the development server

```bash
npm run dev
```

The frontend will be available at:

`http://localhost:5173`

### 3. Backend Connection

The frontend communicates with the FastAPI backend.

By default, local development uses:

`http://127.0.0.1:8000`

The API base URL can be configured using the `VITE_API_BASE_URL` environment variable.

For local development, create a `.env` file in the `frontend/` directory if needed:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Make sure the backend server is running before using the application's data-driven features.

### 4. AI Assistant Configuration

The AI Assistant communicates with the backend API rather than directly accessing an AI model from the browser.

The backend supports:
- OpenRouter API for cloud-based AI responses
- Local Ollama inference when an OpenRouter API key is not configured

For local Ollama usage, make sure the Ollama service and the configured model are available.

## Project Structure

```text
frontend/
├── public/
├── src/
│   ├── assets/
│   ├── Assistant.tsx
│   ├── Assistant.css
│   ├── SolarCalculator.tsx
│   ├── App.tsx
│   ├── App.css
│   ├── index.css
│   └── main.tsx
├── package.json
└── vite.config.ts
```

## Deployment

The frontend is deployed using Vercel.

Production API requests are configured through the `VITE_API_BASE_URL` environment variable, which points to the deployed FastAPI backend.

## Project Status

The frontend is deployed and provides an interactive interface for the energy management dashboard, solar analytics, solar calculator, and AI assistant.