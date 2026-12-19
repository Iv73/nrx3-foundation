CREATE OR REPLACE FUNCTION billing.count_rows(p_table_name text)
RETURNS bigint
LANGUAGE plpgsql
STABLE
AS $$
DECLARE
    v_count bigint;
BEGIN
    IF p_table_name NOT IN ('invoice', 'invoice_line') THEN
        RAISE EXCEPTION 'unsupported table %', p_table_name;
    END IF;

    -- PG-19: dynamic SQL; the identifier goes through format('%I').
    EXECUTE format('SELECT count(*) FROM billing.%I', p_table_name) INTO v_count;
    RETURN v_count;
END;
$$;
