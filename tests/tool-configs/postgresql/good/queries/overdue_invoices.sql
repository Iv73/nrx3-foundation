WITH open_invoice AS (
    SELECT
        i.invoice_id,
        i.customer_id,
        i.issued_at,
        sum(il.quantity * il.unit_price) AS line_total
    FROM billing.invoice AS i
    INNER JOIN billing.invoice_line AS il
        ON i.invoice_id = il.invoice_id
    WHERE
        i.status = 'issued'
        AND i.issued_at >= $1
        AND i.issued_at < $2
    GROUP BY
        i.invoice_id,
        i.customer_id,
        i.issued_at
)

SELECT
    c.customer_id,
    c.email,
    oi.invoice_id,
    oi.line_total,
    coalesce(c.display_name, c.email) AS contact_name,
    date_trunc('second', oi.issued_at) AS issued_at_second,
    rank() OVER (PARTITION BY c.customer_id ORDER BY oi.issued_at DESC) AS invoice_rank
FROM open_invoice AS oi
INNER JOIN billing.customer AS c
    ON oi.customer_id = c.customer_id
WHERE
    NOT EXISTS (
        SELECT 1
        FROM billing.invoice AS paid
        WHERE
            paid.customer_id = c.customer_id
            AND paid.status = 'paid'
    )
ORDER BY oi.issued_at DESC
LIMIT $3;
