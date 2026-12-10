import psycopg
from fastapi import FastAPI, HTTPException

from app.db import get_connection

app = FastAPI(title="Wiremit Transfers Service")


@app.get("/health")
def health():
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1")
    except psycopg.Error:
        raise HTTPException(status_code=503, detail="Database unreachable")
    return {"status": "ok"}