
{{ config(materialized='table') }}

SELECT
    DATE(SAFE_CAST(datetime AS TIMESTAMP)) AS observation_date,

    COUNT(DISTINCT plume_id) AS total_plumes,

    COUNT(*) AS total_records,

    ROUND(AVG(emission_auto), 2) AS avg_emission,

    ROUND(MAX(emission_auto), 2) AS max_emission,

    ROUND(AVG(emission_uncertainty_auto), 2)
        AS avg_uncertainty

FROM {{ ref('stg_carbon_mapper_oil_gas') }}

WHERE
    datetime IS NOT NULL

GROUP BY observation_date

ORDER BY observation_date
