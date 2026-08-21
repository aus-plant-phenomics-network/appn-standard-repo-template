-- Staging model: one-to-one with a source table (§6).
--
-- Staging does renaming and casting only. No business logic, no joins, no
-- filtering beyond hard-deleted rows. If you are tempted to add a CASE
-- statement here, it belongs in an intermediate model.
--
-- Naming: stg_<system>__<entity>. Double underscore separates the source
-- system from the entity.

WITH source AS (

    SELECT
        m.measurement_id,
        m.dataset_id,
        m.metric_code,
        m.value_numeric,
        m.recorded_at,
        m.is_valid,
        m.created_at,
        m.updated_at
    FROM {{ source('appn_portal', 'measurement') }} AS m
    WHERE m.deleted_at IS NULL

),

renamed AS (

    SELECT
        -- Identifiers stay text even when they look numeric (§4.3 applies here
        -- too: a leading zero lost to an integer cast never comes back).
        CAST(src.measurement_id AS VARCHAR) AS measurement_id,
        CAST(src.dataset_id AS VARCHAR)     AS dataset_id,
        CAST(src.metric_code AS VARCHAR)    AS metric_code,
        CAST(src.value_numeric AS NUMERIC)  AS value_numeric,
        -- Timestamps stored in UTC with timezone awareness; convert for
        -- display only (§6).
        CAST(src.recorded_at AS TIMESTAMPTZ) AS recorded_at,
        CAST(src.is_valid AS BOOLEAN)        AS is_valid,
        CAST(src.created_at AS TIMESTAMPTZ)  AS created_at,
        CAST(src.updated_at AS TIMESTAMPTZ)  AS updated_at
    FROM source AS src

)

SELECT
    r.measurement_id,
    r.dataset_id,
    r.metric_code,
    r.value_numeric,
    r.recorded_at,
    r.is_valid,
    r.created_at,
    r.updated_at
FROM renamed AS r;
