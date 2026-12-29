
version: 2

models:
  - name: stg_carbon_mapper_oil_gas
    description: "Cleaned methane emissions data for the oil and gas sector"

    columns:
      - name: plume_id
        description: "Unique identifier for each methane plume"
        data_tests:
          - not_null
          - unique

      - name: gas
        data_tests:
          - not_null
          - accepted_values:
              arguments:
                values: ['CH4']

      - name: ipcc_sector
        data_tests:
          - accepted_values:
              arguments:
                values: ['Oil & Gas (1B2)']
