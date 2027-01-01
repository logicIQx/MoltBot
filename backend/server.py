"""Uvicorn entrypoint for the EnzyBot API.

Run from the backend directory:

    uvicorn server:app --reload --host 0.0.0.0 --port 8000
"""

from enzybot.main import create_app

app = create_app()
