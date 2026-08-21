-- Dimension model: dim_<entity> (§6).
--
-- Cheap logic over a small table, so a view is the right materialisation —
-- there is nothing to gain from storing it.

{{ config(materialized='view') }}

SELECT
    ds.dataset_id,
    -- Columns never repeat the table name: dataset.name, not dataset_name (§6).
    ds.name,
    ds.reference_code,
    ds.project_id,
    ds.is_embargoed,
    ds.created_at,
    ds.updated_at
FROM {{ ref('stg_appn_portal__dataset') }} AS ds;
