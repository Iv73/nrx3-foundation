BEGIN;

SELECT plan(1);

INSERT INTO billing.customer (email, display_name, country_code)
VALUES ('ana@example.com', 'Ana', 'CA');

SELECT throws_ok(
    $$SELECT billing.mark_invoice_paid(-1, now())$$,
    'P0002',
    'invoice -1 does not exist',
    'mark_invoice_paid rejects an unknown invoice'
);

SELECT finish();

ROLLBACK;
