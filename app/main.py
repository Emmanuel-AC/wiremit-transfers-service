from decimal import Decimal

import psycopg
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.db import get_connection
from app.fees import calculate_fee

MIN_AMOUNT = Decimal("10")
MAX_AMOUNT = Decimal("1000")
MAX_ID = 2**63 - 1  # largest value a BIGINT column can hold

app = FastAPI(title="Wiremit Transfers Service")


# ---------- error handling ----------

@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    """Return 400 with a readable message instead of FastAPI's default 422."""
    problems = []
    for err in exc.errors():
        field = ".".join(str(p) for p in err["loc"] if p != "body")
        problems.append(f"{field}: {err['msg']}" if field else err["msg"])
    return JSONResponse(status_code=400, content={"detail": "; ".join(problems)})


@app.exception_handler(psycopg.OperationalError)
async def database_down_handler(request: Request, exc: psycopg.OperationalError):
    return JSONResponse(status_code=503, content={"detail": "Database unreachable"})


# ---------- models and helpers ----------

class TransferCreate(BaseModel):
    customerId: int = Field(gt=0, le=MAX_ID)
    recipientId: int = Field(gt=0, le=MAX_ID)
    amount: Decimal = Field(decimal_places=2)


def transfer_json(row: dict) -> dict:
    """Shape a database row for the API. Money is returned as strings to stay exact."""
    return {
        "id": row["id"],
        "customerId": row["customer_id"],
        "recipientId": row["recipient_id"],
        "amount": f"{row['amount']:.2f}",
        "fee": f"{row['fee']:.2f}",
        "total": f"{row['total']:.2f}",
        "status": row["status"],
        "createdAt": row["created_at"].isoformat(),
    }


# ---------- endpoints ----------

@app.get("/health")
def health():
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1")
    except psycopg.Error:
        raise HTTPException(status_code=503, detail="Database unreachable")
    return {"status": "ok"}


@app.post("/transfers", status_code=201)
def create_transfer(body: TransferCreate):
    if not (MIN_AMOUNT <= body.amount <= MAX_AMOUNT):
        raise HTTPException(
            status_code=400,
            detail="amount must be between 10 and 1000 USD",
        )

    fee = calculate_fee(body.amount)
    total = body.amount + fee

    with get_connection() as conn:
        customer = conn.execute(
            "SELECT id FROM customers WHERE id = %s", (body.customerId,)
        ).fetchone()
        if customer is None:
            raise HTTPException(status_code=400, detail="customer does not exist")

        recipient = conn.execute(
            "SELECT id FROM recipients WHERE id = %s AND customer_id = %s",
            (body.recipientId, body.customerId),
        ).fetchone()
        if recipient is None:
            raise HTTPException(
                status_code=400,
                detail="recipient does not exist or does not belong to this customer",
            )

        row = conn.execute(
            """
            INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status)
            VALUES (%s, %s, %s, %s, %s, 'PENDING')
            RETURNING *
            """,
            (body.customerId, body.recipientId, body.amount, fee, total),
        ).fetchone()

    return transfer_json(row)