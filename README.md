# AI QA Agent System — Integrated Workflow

End-to-end AI-powered QA automation workspace combining:
- **Existing QA Agent Definitions** (`.github/agents/*.agent.md`)
- **Existing Playwright TypeScript Framework & Execution Wrapper** (`test-scripts/run-qa-execution.cjs`)
- **Unified QA MCP Server** (`mcp_server/server.py`)
- **FastAPI + WebSocket Orchestrator Backend** (`backend/`)
- **PostgreSQL Persistence**
- **React + TypeScript Single-Screen Workflow UI** (`frontend/`)

## Prerequisites

1. **PostgreSQL 17** running on `localhost:5432` with database `ai_qa_agent_system` (configured in `backend/.env`).
2. **Ollama** running locally on `http://127.0.0.1:11434` (default model `llama3.2:latest`), or configure `LLM_PROVIDER` (`openai`, `gemini`, `groq`) and its API key in `backend/.env`.
3. **Node.js** & **Playwright Chromium** installed in `test-scripts/`.

## Running the Integrated System

### 1. Start FastAPI Backend (includes WebSocket & MCP Client Bridge)
```powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 2. Start React + TypeScript Frontend
```powershell
cd frontend
npm run dev
```

Open **http://localhost:5173/workflow** to submit an Application URL, Requirements Document (`PDF`, `DOCX`, `TXT`, `MD`), or both and watch all 6 stages run automatically on one screen.

### 3. Standalone Unified MCP Server (stdio)
```powershell
cd backend
.\.venv\Scripts\python.exe ..\mcp_server\server.py
```
