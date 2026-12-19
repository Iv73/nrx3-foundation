INSERT INTO billing.customer (email, display_name, country_code)
VALUES ($1, $2, $3)
ON CONFLICT (email) DO UPDATE
    SET
        display_name = excluded.display_name,
        country_code = excluded.country_code
RETURNING customer_id, created_at;
