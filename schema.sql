-- Wiremit transfers service: database schema (PostgreSQL)

CREATE TABLE customers (
    id          BIGSERIAL PRIMARY KEY,
    full_name   VARCHAR(100) NOT NULL,
    email       VARCHAR(255) NOT NULL UNIQUE,
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE recipients (
    id          BIGSERIAL PRIMARY KEY,
    customer_id BIGINT       NOT NULL REFERENCES customers(id),
    full_name   VARCHAR(100) NOT NULL,
    phone       VARCHAR(20),
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT now(),
    UNIQUE (id, customer_id)
);

CREATE TABLE transfers (
    id           BIGSERIAL PRIMARY KEY,
    customer_id  BIGINT        NOT NULL REFERENCES customers(id),
    recipient_id BIGINT        NOT NULL,
    amount       NUMERIC(12,2) NOT NULL CHECK (amount BETWEEN 10 AND 1000),
    fee          NUMERIC(12,2) NOT NULL CHECK (fee >= 2.00),
    total        NUMERIC(12,2) NOT NULL,
    status       VARCHAR(10)   NOT NULL DEFAULT 'PENDING'
                 CHECK (status IN ('PENDING', 'PAID', 'FAILED', 'CANCELLED')),
    created_at   TIMESTAMPTZ   NOT NULL DEFAULT now(),

    CONSTRAINT total_is_amount_plus_fee CHECK (total = amount + fee),
    CONSTRAINT recipient_belongs_to_customer
        FOREIGN KEY (recipient_id, customer_id)
        REFERENCES recipients (id, customer_id)
);

CREATE INDEX idx_recipients_customer ON recipients (customer_id);
CREATE INDEX idx_transfers_customer_created ON transfers (customer_id, created_at DESC);
CREATE INDEX idx_transfers_status_created ON transfers (status, created_at);