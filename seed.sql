-- Sample data for the Wiremit transfers service
-- Fees follow the rule: 3% of amount, minimum 2.00. total = amount + fee.

INSERT INTO customers (full_name, email) VALUES
    ('Tendai Moyo',     'tendai.moyo@example.com'),
    ('Rudo Chikwanha',  'rudo.chikwanha@example.com'),
    ('Farai Ncube',     'farai.ncube@example.com'),
    ('Nyasha Dube',     'nyasha.dube@example.com');   -- has no transfers (used by query c)

INSERT INTO recipients (customer_id, full_name, phone) VALUES
    (1, 'Grace Moyo',      '+263771000001'),
    (1, 'Blessing Moyo',   '+263771000002'),
    (2, 'Tapiwa Chikwanha','+263771000003'),
    (3, 'Memory Ncube',    '+263771000004');

INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status, created_at) VALUES
    (1, 1,  100.00,  3.00,  103.00, 'PAID',      now() - interval '35 days'),
    (1, 1,   50.00,  2.00,   52.00, 'PAID',      now() - interval '3 days'),
    (1, 2,  250.00,  7.50,  257.50, 'PENDING',   now() - interval '5 hours'),
    (1, 2,   10.00,  2.00,   12.00, 'CANCELLED', now() - interval '2 days'),
    (2, 3, 1000.00, 30.00, 1030.00, 'PAID',      now() - interval '1 day'),
    (2, 3,   66.67,  2.00,   68.67, 'FAILED',    now() - interval '20 days'),
    (2, 3,  500.00, 15.00,  515.00, 'PENDING',   now() - interval '26 hours'),
    (3, 4,   75.00,  2.25,   77.25, 'PENDING',   now() - interval '30 minutes'),
    (3, 4,  120.00,  3.60,  123.60, 'PAID',      now() - interval '2 hours'),
    (3, 4,   20.00,  2.00,   22.00, 'CANCELLED', now() - interval '40 days');