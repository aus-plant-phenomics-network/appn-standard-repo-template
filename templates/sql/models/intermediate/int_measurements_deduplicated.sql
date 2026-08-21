-- Intermediate model: int_<entity>_<verb> (§6).
--
-- The upstream portal re-sends a measurement when a technician corrects it,
-- keeping the same measurement_id and bumping updated_at. We keep the latest
-- version of each, rather than the first, so corrections win.

WITH ranked_measurements AS (

    SELECT
        m.measurement_id,
        m.dataset_id,
        m.metric_code,
        m.value_numeric,
        m.recorded_at,
        m.is_valid,
        m.updated_at,
        ROW_NUMBER() OVER (
            PARTITION BY m.measurement_id
            ORDER BY m.updated_at DESC
        ) AS recency_rank
    FROM {{ ref('stg_appn_portal__measurement') }} AS m

)

SELECT
    rm.measurement_id,
    rm.dataset_id,
    rm.metric_code,
    rm.value_numeric,
    rm.recorded_at,
    rm.is_valid,
    rm.updated_at
FROM ranked_measurements AS rm
WHERE rm.recency_rank = 1;
