# wiremit-transfers-service
# Wiremit Transfers Service

First version of Wiremit's transfers service. Customers send USD to saved recipients.
The fee is 3% of the amount with a minimum of USD 2.00, and the customer pays amount + fee.
Amounts must be between USD 10 and USD 1,000.

Built by Emmanuel Anesu Chingwena for the Wiremit Graduate Trainee (Engineering) take-home practical.

**Stack:** Python 3.13, FastAPI, PostgreSQL 16, psycopg 3, pytest, Docker Compose, GitHub Actions.

## Where I focused and why

I focused on **backend correctness** and a **reproducible setup (Docker and CI)**.

This service moves money, so the two mistakes that cost the most are wrong maths and a
setup that only works on one person's machine. I attempted every task, got each part
working, and then spent my extra time on those two areas.

**Backend correctness**
- **Exact money handling.** `Decimal` in Python and `NUMERIC(12,2)` in PostgreSQL, with no
  floats anywhere. The API returns amounts as strings such as `"257.50"`.
- **Fixed fee calculation.** The original function had several bugs: `0.3` instead of
  `0.03`, `==` instead of `=` so the minimum fee was never applied, `round()` to whole
  dollars, and float arithmetic. The new version rounds half up to the cent and is covered
  by unit tests for the brief's examples and the boundaries around the minimum fee.
- **Clear validation and status codes.** 201, 400, 404 and 409, each with a readable message.
- **Safe cancelling.** Cancel is a single `UPDATE ... WHERE status = 'PENDING'`, so the
  check and the change happen together and two simultaneous requests cannot both succeed.
- **Database constraints as a second line of defence.** The database enforces the allowed
  statuses, the 10 to 1,000 amount range, `total = amount + fee`, and that a recipient
  belongs to the customer making the transfer.

**Reproducible setup**
- `docker compose up --build` starts the database and the API and loads `schema.sql` and
  `seed.sql`. Nothing else needs installing.
- Database settings come from environment variables. `.env.example` is committed with
  placeholder values and the real `.env` is git-ignored.
- GitHub Actions runs the tests against a real PostgreSQL service on every push.

I did not build a web or mobile interface. It is listed under "What I would do next".

## Run the service

Requirement: Docker Desktop (or Docker Engine with the Compose plugin).

```
git clone https://github.com/Emmanuel-AC/wiremit-transfers-service.git
cd wiremit-transfers-service
copy .env.example .env        # macOS/Linux: cp .env.example .env
docker compose up --build
```

The API is at http://localhost:8000 and the interactive docs are at http://localhost:8000/docs.
Compose starts PostgreSQL, loads `schema.sql` and `seed.sql` on first start, then starts the API.

To reset the database to the sample data:

```
docker compose down -v
docker compose up --build
```

## Quick try (curl)

On Windows use Command Prompt, or `curl.exe` in PowerShell.

```
curl -i http://localhost:8000/health
curl -i http://localhost:8000/customers/1/transfers
curl -i -X PATCH http://localhost:8000/transfers/3/cancel
```

Create a transfer by saving this as `body.json`:

```json
{"customerId": 1, "recipientId": 1, "amount": 250}
```

then run:

```
curl -i -X POST http://localhost:8000/transfers -H "Content-Type: application/json" -d @body.json
```

## Endpoints

| Method | Path | Result |
|---|---|---|
| GET | `/health` | `{"status": "ok"}`, or 503 if the database is unreachable |
| POST | `/transfers` | 201 with the new PENDING transfer, 400 for invalid input |
| GET | `/transfers/{id}` | 200, or 404 |
| PATCH | `/transfers/{id}/cancel` | 200, 404 if missing, 409 if not PENDING |
| GET | `/customers/{id}/transfers` | 200 newest first, optional `?status=`; 404 if the customer is missing, 400 for a bad status |

## Run the tests

The API tests use a real PostgreSQL, so start the database first.

```
docker compose up -d db
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # skip if you already did
python -m pytest -v
```

CI (GitHub Actions) runs the same tests on every push against a PostgreSQL service container.

## SQL

`schema.sql` creates the tables, `seed.sql` loads 4 customers, 4 recipients and 10 transfers,
and `queries.sql` holds the three required queries. Run the queries with:

```
type queries.sql | docker compose exec -T db psql -U wiremit -d transfers
```

(macOS/Linux: `docker compose exec -T db psql -U wiremit -d transfers < queries.sql`)

## Assumptions

- `customers` and `recipients` hold only minimal columns (name, email or phone).
- The fee rounds half up to the cent. 3% of 66.67 is 2.0001, so the fee is 2.00.
- All invalid input returns 400 (FastAPI's default 422 is converted), including an unknown
  customer or a recipient that belongs to someone else in `POST /transfers`. A missing
  transfer or customer in a GET or PATCH URL returns 404.
- IDs in URLs are limited to 32-bit values to keep the API docs usable.
- Query (b) counts only PENDING and PAID transfers, because cancelled and failed transfers
  did not move money. "This month" is the current calendar month in the database time zone.
- Seed dates are relative to `now()`, so query results depend on the day you run them.
- Only PENDING transfers can be cancelled. There is no endpoint yet that marks a transfer
  PAID or FAILED.
- The seed data assumes ids start at 1, which holds on a fresh database.

## What I would do next

- Add database migrations (for example Alembic) instead of loading SQL on first start.
- Use a connection pool.
- Add authentication so a customer can only see their own transfers.
- Add pagination to the customer transfers list.
- Add idempotency keys to `POST /transfers` so a retry cannot create a duplicate.
- Add an endpoint or worker to move transfers to PAID or FAILED.
- Test the cancel race with concurrent requests.
- Add a small web page to create and view transfers.