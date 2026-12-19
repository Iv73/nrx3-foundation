CREATE OR REPLACE FUNCTION billing.mark_invoice_paid(
    p_invoice_id bigint,
    p_paid_at timestamptz
)
RETURNS void
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = billing, pg_temp
AS $$
DECLARE
    v_status text;
BEGIN
    SELECT i.status INTO v_status
    FROM billing.invoice AS i
    WHERE i.invoice_id = p_invoice_id
    FOR UPDATE;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'invoice % does not exist', p_invoice_id USING ERRCODE = 'no_data_found';
    END IF;

    IF v_status <> 'issued' THEN
        RAISE EXCEPTION 'invoice % is %, expected issued', p_invoice_id, v_status
            USING ERRCODE = 'check_violation';
    END IF;

    UPDATE billing.invoice AS i
    SET
        status = 'paid',
        paid_at = p_paid_at
    WHERE i.invoice_id = p_invoice_id;
END;
$$;
