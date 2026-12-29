{{ config(materialized='table') }}

SELECT
    country_clean AS country,
    region_clean AS region,
    place_clean AS place,

    COUNT(DISTINCT plume_id) AS total_plumes,

    ROUND(AVG(emission_auto), 2) AS avg_emission,

    ROUND(MAX(emission_auto), 2) AS max_emission,

    ROUND(AVG(emission_uncertainty_auto), 2)
        AS avg_uncertainty

FROM {{ ref('stg_carbon_mapper_oil_gas') }}

WHERE
    country_clean IS NOT NULL

GROUP BY
    country,
    region,
    place

ORDER BY
    total_plumes DESC