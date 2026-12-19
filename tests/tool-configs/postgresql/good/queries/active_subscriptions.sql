CREATE OR REPLACE VIEW billing.active_subscription AS
SELECT
    s.subscription_id,
    s.customer_id,
    s.tier,
    s.settings ->> 'locale' AS locale,
    s.starts_at AT TIME ZONE 'UTC' AS starts_at_utc,
    coalesce(s.ends_at, s.starts_at + billing.default_renewal_period()) AS renewal_at
FROM billing.subscription AS s
WHERE
    s.is_active
    AND s.starts_at <= now();
