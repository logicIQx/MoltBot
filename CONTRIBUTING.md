# Contributing to EnzyBot

Thanks for taking a look. This is a small full-stack project: an Expo client and a FastAPI API backed by MongoDB.

## Local setup

1. Copy `.env.example` values into `backend/.env` and `frontend/.env`.
2. Start MongoDB locally.
3. Install and run the API from `backend/`.
4. Install and run the Expo app from `frontend/`.

See the README for exact commands.

## Checks before a pull request

```bash
python -m pip install -r backend/requirements-dev.txt
ruff check backend tests
ruff format --check backend tests
pytest -q

cd frontend
npm ci
npm run lint
npm run typecheck
```

Keep README claims limited to behavior the code actually implements.
