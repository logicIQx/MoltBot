<p align="center">
  <img src="docs/banner.svg" alt="EnzyBot banner" width="100%" />
</p>

<p align="center">
  <img src="docs/logo.svg" alt="EnzyBot logo" width="72" height="72" />
</p>

<h1 align="center">EnzyBot</h1>

<p align="center">
  NZ Bot — a small full-stack status app with an Expo client, FastAPI API, and MongoDB.
</p>

<p align="center">
  <a href="https://github.com/logicIQx/EnzyBot/actions/workflows/ci.yml"><img src="https://github.com/logicIQx/EnzyBot/actions/workflows/ci.yml/badge.svg" alt="CI status" /></a>
  <img src="https://img.shields.io/badge/license-MIT-0F766E" alt="MIT license" />
  <img src="https://img.shields.io/badge/python-3.12-3776AB" alt="Python 3.12" />
  <img src="https://img.shields.io/badge/FastAPI-0.115-009688" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Expo-SDK%2054-000020" alt="Expo SDK 54" />
  <img src="https://img.shields.io/badge/MongoDB-status__checks-47A248" alt="MongoDB" />
</p>

EnzyBot (short name **NZ Bot**) records named status checks from a web/mobile client and stores them through a FastAPI service. This repository is not the OpenClaw / MoltBot agent runtime. It started as an Emergent.sh starter and is now maintained under the EnzyBot name.

## Features

- Health check endpoint that confirms the API can reach its data store
- Create and list status checks with server-side validation
- Expo UI for API health, submitting a client name, and reviewing recent checks
- Environment-based configuration with example files and no committed secrets
- Pytest coverage for the API, Ruff linting, frontend lint/typecheck, and GitHub Actions CI

There is no chat model, agent loop, or third-party messaging integration in this codebase.

## Screenshots

Desktop:

![EnzyBot desktop UI](docs/screenshots/enzybot-desktop.png)

Mobile:

![EnzyBot mobile UI](docs/screenshots/enzybot-mobile.png)

## Architecture

```mermaid
flowchart LR
  UI["Expo client<br/>EnzyBot / NZ Bot"] -->|HTTP JSON| API["FastAPI<br/>/api"]
  API --> Store["Status store"]
  Store --> Mongo["MongoDB"]
```

| Layer | Location | Role |
| --- | --- | --- |
| Client | `frontend/` | Expo Router UI |
| API | `backend/` | FastAPI routes, validation, CORS |
| Data | MongoDB | `status_checks` collection |

## Quick start

MongoDB must be running locally.

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn server:app --reload --host 0.0.0.0 --port 8000
```

In a second terminal:

```bash
cd frontend
npm install
npx expo start --web
```

The UI expects the API at `EXPO_PUBLIC_BACKEND_URL` (default example: `http://localhost:8000`).

## Environment variables

| Variable | Where | Purpose |
| --- | --- | --- |
| `MONGO_URL` | backend | MongoDB connection string |
| `DB_NAME` | backend | Database name |
| `CORS_ORIGINS` | backend | Comma-separated browser origins allowed to call the API |
| `EXPO_PUBLIC_BACKEND_URL` | frontend | Base URL of the FastAPI server |

These names are unchanged from the original starter so existing local setup notes still apply.

## API

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/api/` | Identifies the API as EnzyBot / NZ Bot |
| `GET` | `/api/health` | Returns API and database health |
| `POST` | `/api/status` | Saves a status check (`client_name`) |
| `GET` | `/api/status` | Lists recent status checks, newest first |

## Tests and lint

```bash
pip install -r backend/requirements-dev.txt
ruff check backend tests
ruff format --check backend tests
pytest -q

cd frontend
npm install
npm run lint
npm run typecheck
```

API tests use an in-memory store, so they do not need a live MongoDB.

## Tech stack

- Python 3.12, FastAPI, Motor, Pydantic, pytest, Ruff
- Expo SDK 54, React Native, Expo Router, TypeScript
- MongoDB

## Project layout

```text
backend/            FastAPI app and Python dependencies
frontend/           Expo client
tests/              pytest suite for the API
docs/               logo and banner
.github/workflows   CI workflow
```

## License

MIT. See [LICENSE](LICENSE).
