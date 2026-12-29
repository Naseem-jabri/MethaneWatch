
{{ config(materialized='table') }}

SELECT
    country_clean AS country,
    COUNT(DISTINCT plume_id) AS total_plumes,
    COUNT(*) AS total_records,
    ROUND(AVG(emission_auto), 2) AS avg_emission,
    ROUND(SUM(emission_auto), 2) AS total_emission,
    ROUND(AVG(emission_uncertainty_auto), 2) AS avg_uncertainty

FROM {{ ref('stg_carbon_mapper_oil_gas') }}

WHERE country_clean IS NOT NULL

GROUP BY country_clean

ORDER BY total_emission DESC
