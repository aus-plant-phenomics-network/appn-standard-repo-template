-- Flyway-style migration: versioned, forward-only, checked into the repo (§6).
--
-- Naming: V<version>__<snake_case_description>.sql
-- Test against production-shaped data before release, and write the rollback
-- plan into the PR description even though this migration is additive.

BEGIN;

CREATE TABLE IF NOT EXISTS analytics.dataset (
    -- Primary key is <table>_id so joins read naturally and USING works (§6).
    dataset_id      VARCHAR(64)  NOT NULL,
    name            TEXT         NOT NULL,
    reference_code  VARCHAR(10)  NOT NULL,
    project_id      VARCHAR(64)  NOT NULL,
    -- Booleans are is_/has_ prefixed, NOT NULL, with a default (§6).
    is_embargoed    BOOLEAN      NOT NULL DEFAULT FALSE,
    created_at      TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    deleted_at      TIMESTAMPTZ,

    -- Self-describing constraint names: they are what you read in the error
    -- message, which is exactly when you need them to make sense (§6).
    CONSTRAINT pk_dataset PRIMARY KEY (dataset_id),
    CONSTRAINT uq_dataset_reference_code UNIQUE (reference_code),
    CONSTRAINT ck_dataset_reference_code_format
        CHECK (reference_code ~ '^[A-Z]{3}-[0-9]{6}$')
);

CREATE TABLE IF NOT EXISTS analytics.measurement (
    measurement_id  VARCHAR(64)  NOT NULL,
    -- Foreign keys match the referenced primary key exactly (§6).
    dataset_id      VARCHAR(64)  NOT NULL,
    metric_code     VARCHAR(32)  NOT NULL,
    value_numeric   NUMERIC(18, 6),
    -- Timestamps use _at, dates use _on (§6).
    recorded_at     TIMESTAMPTZ  NOT NULL,
    recorded_on     DATE         GENERATED ALWAYS AS (CAST(recorded_at AS DATE)) STORED,
    is_valid        BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    deleted_at      TIMESTAMPTZ,

    CONSTRAINT pk_measurement PRIMARY KEY (measurement_id),
    CONSTRAINT fk_measurement_dataset
        FOREIGN KEY (dataset_id) REFERENCES analytics.dataset (dataset_id),
    CONSTRAINT ck_measurement_value_non_negative
        CHECK (value_numeric IS NULL OR value_numeric >= 0)
);

CREATE INDEX IF NOT EXISTS ix_measurement_recorded_on
    ON analytics.measurement (recorded_on);

CREATE INDEX IF NOT EXISTS ix_measurement_dataset_id
    ON analytics.measurement (dataset_id);

COMMIT;
