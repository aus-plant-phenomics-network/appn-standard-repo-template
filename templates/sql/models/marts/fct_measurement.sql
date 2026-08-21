-- Fact model: fct_<business_process> (§6).
--
-- Materialised incrementally: a full rebuild scans the whole measurement
-- history, which is expensive and gets more so every month. The lookback
-- window absorbs late-arriving corrections from the portal.

{{
    config(
        materialized='incremental',
        unique_key='measurement_id',
        incremental_strategy='merge'
    )
}}

WITH measurements AS (

    SELECT
        m.measurement_id,
        m.dataset_id,
        m.metric_code,
        m.value_numeric,
        m.recorded_at,
        m.is_valid,
        m.updated_at
    FROM {{ ref('int_measurements_deduplicated') }} AS m

    {% if is_incremental() %}
        -- Corrections arrive up to 7 days after the original reading.
        WHERE m.updated_at >= (
            SELECT MAX(existing.updated_at) - INTERVAL '7 days'
            FROM {{ this }} AS existing
        )
    {% endif %}

),

with_dataset AS (

    SELECT
        m.measurement_id,
        m.dataset_id,
        ds.project_id,
        m.metric_code,
        m.value_numeric,
        m.recorded_at,
        CAST(m.recorded_at AS DATE) AS recorded_on,
        m.is_valid,
        m.updated_at
    FROM measurements AS m
    -- Explicit JOIN with an ON clause; no comma joins (§6).
    INNER JOIN {{ ref('dim_dataset') }} AS ds
        ON m.dataset_id = ds.dataset_id

)

SELECT
    wd.measurement_id,
    wd.dataset_id,
    wd.project_id,
    wd.metric_code,
    wd.value_numeric,
    wd.recorded_at,
    wd.recorded_on,
    wd.is_valid,
    wd.updated_at
FROM with_dataset AS wd;
