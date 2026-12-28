# Campus Energy Intelligence – Frontend

The frontend of Campus Energy Intelligence, an AI-powered campus energy management and microgrid simulation platform.

Built with React and TypeScript, the application provides an interactive interface for exploring campus energy performance, analyzing solar generation scenarios, and interacting with a locally hosted AI assistant.

## Features

### Energy Dashboard
- Campus-wide energy performance overview
- Building-level electricity demand visualization
- Energy consumption analysis

### Solar Analytics
- Solar generation and installation capacity analysis
- Comparison of multiple solar deployment scenarios
- Solar coverage and grid import visualization

### AI Energy Assistant
- Natural-language interaction with campus energy data
- AI-generated explanations of energy performance
- Scenario comparisons presented in Markdown tables and lists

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

### 3. Backend connection

The frontend communicates with the FastAPI backend running at:

`http://127.0.0.1:8000`

Make sure the backend server and the local Ollama service are running before using the AI Assistant.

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

## Project Status

Under active development.