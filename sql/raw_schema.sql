-- Raw schema for HM Land Registry Price Paid Data
-- Deliberately permissive types: dbt staging models handle all real casting/cleaning.

CREATE SCHEMA IF NOT EXISTS raw;

CREATE TABLE IF NOT EXISTS raw.price_paid (
    transaction_id      TEXT,
    price                TEXT,
    date_of_transfer     TEXT,
    postcode              TEXT,
    property_type         TEXT,
    old_new                TEXT,
    duration                TEXT,
    paon                      TEXT,
    saon                      TEXT,
    street                    TEXT,
    locality                  TEXT,
    town_city                 TEXT,
    district                  TEXT,
    county                    TEXT,
    ppd_category_type         TEXT,
    record_status              TEXT
);