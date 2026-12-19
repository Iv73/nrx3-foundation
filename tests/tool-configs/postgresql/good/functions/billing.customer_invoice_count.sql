CREATE OR REPLACE FUNCTION billing.customer_invoice_count(p_customer_id bigint)
RETURNS bigint
LANGUAGE sql
STABLE
AS $$
    SELECT count(*)
    FROM billing.invoice AS i
    WHERE i.customer_id = p_customer_id;
$$;
