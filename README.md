# AgriInfluence AI

North America Agricultural Influencer Marketing Platform.

This repository contains the initial runnable foundation only. Business features will be added incrementally.

## Project structure

```text
agri-influence-ai/
  frontend/   React, TypeScript, Vite, and Tailwind CSS
  backend/    FastAPI, SQLAlchemy, and SQLite
  docs/       Project documentation
```

## Prerequisites

- Node.js 20 or newer
- pnpm 10 or newer
- Python 3.12 or newer

## Run the backend

From `backend/`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API runs at `http://127.0.0.1:8000`. Check it at `http://127.0.0.1:8000/api/health` or open the interactive documentation at `http://127.0.0.1:8000/docs`.

## Run the frontend

From `frontend/` in a second terminal:

```powershell
pnpm install
pnpm dev
```

Open `http://localhost:5173`. During development, Vite proxies frontend requests beginning with `/api` to the backend at port 8000.

## Verification commands

Backend, from `backend/`:

```powershell
pytest
```

Frontend, from `frontend/`:

```powershell
pnpm lint
pnpm build
```

