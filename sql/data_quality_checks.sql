-- Master Data Quality checks — SQL equivalents of the pytest suite.
-- ANSI / Databricks-SQL flavour. Each query should return ZERO rows when data is clean,
-- so they slot straight into a warehouse DQ job or a dbt singular test.

-- 1. Completeness — mandatory customer fields not null/blank
SELECT *
FROM customers
WHERE customer_id IS NULL OR TRIM(customer_id) = ''
   OR full_name  IS NULL OR TRIM(full_name)  = ''
   OR email      IS NULL OR TRIM(email)       = ''
   OR site_id    IS NULL OR TRIM(site_id)     = ''
   OR country    IS NULL OR TRIM(country)     = '';

-- 2. Uniqueness — duplicate customer primary keys
SELECT customer_id, COUNT(*) AS n
FROM customers
GROUP BY customer_id
HAVING COUNT(*) > 1;

-- 3. Referential integrity — customers pointing at a non-existent site
SELECT c.*
FROM customers c
LEFT JOIN sites s ON c.site_id = s.site_id
WHERE s.site_id IS NULL;

-- 4a. Validity — malformed email addresses
SELECT *
FROM customers
WHERE email NOT RLIKE '^[^@[:space:]]+@[^@[:space:]]+\\.[^@[:space:]]+$';

-- 4b. Validity — disallowed country codes
SELECT *
FROM customers
WHERE country NOT IN ('GB', 'IE');

-- 4c. Validity — product prices out of range
SELECT *
FROM products
WHERE price <= 0 OR price > 1000;

-- 5. Duplicate detection — same person at the same site
SELECT full_name, site_id, COUNT(*) AS n
FROM customers
GROUP BY full_name, site_id
HAVING COUNT(*) > 1;

-- 6. Source-to-target reconciliation — keys present in one side only
SELECT 'missing_in_target' AS issue, s.customer_id
FROM source_system_customers s
LEFT JOIN customers t ON s.customer_id = t.customer_id
WHERE t.customer_id IS NULL
UNION ALL
SELECT 'extra_in_target' AS issue, t.customer_id
FROM customers t
LEFT JOIN source_system_customers s ON s.customer_id = t.customer_id
WHERE s.customer_id IS NULL;
