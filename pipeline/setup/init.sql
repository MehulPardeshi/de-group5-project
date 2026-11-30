-- Runs once, the first time the database container starts.
-- raw: data exactly as downloaded (no constraints that could drop rows).
-- clean: typed, deduplicated, cleaned tables built from raw.
CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS clean;
-- integrated: datasets linked by airport and date (Milestone 3).
-- serving: tables the analysis reads from (Milestone 3).
CREATE SCHEMA IF NOT EXISTS integrated;
CREATE SCHEMA IF NOT EXISTS serving;
