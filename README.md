# MethaneWatch
### An End-to-End Data Engineering Pipeline for Methane Emissions Monitoring

MethaneWatch is an end-to-end data engineering project designed to collect, process, transform, and visualize methane (CH₄) emissions data, with a particular focus on the Oil & Gas sector.

The project uses real-world data from Carbon Mapper to build an automated data pipeline that transforms raw methane observations into structured analytical datasets and interactive visualizations.

---

## 1. Project Overview

### Problem Statement
Methane is a potent greenhouse gas, and monitoring its emissions is important for understanding their distribution and identifying emission patterns 
across locations and time. However, raw environmental observations are not always immediately suitable for analysis.
They need to be collected, processed, validated, and transformed into meaningful datasets.
MethaneWatch addresses this challenge by building an automated data pipeline that:

- Collects methane plume observations from a public data source
- Loads new records incrementally into a cloud data warehouse
- Transforms raw data into analytical models
- Automates data ingestion through workflow orchestration
- Provides interactive dashboards for exploring methane emission patterns

### Project Objectives

- Build an automated data ingestion pipeline using Python
- Store raw data in Google BigQuery
- Transform and test analytical datasets using dbt
- Schedule pipeline execution using Apache Airflow
- Implement automated failure notifications
- Visualize methane emission insights using Looker Studio

-------------------------------------------------------------------------------------------------------

## 2. Data Sources

### Carbon Mapper

The primary data source for this project is **Carbon Mapper**, which provides publicly accessible observations of methane 
and carbon dioxide emissions detected through satellite and aircraft-based measurements

- Website: https://carbonmapper.org/
- Open Data Portal: https://data.carbonmapper.org/
- API Endpoint: https://api.carbonmapper.org/api/v1/catalog/plume-csv

### Data Collection Configuration

| Parameter | Configuration |
|---|---|
| Data Source | Carbon Mapper API |
| API Endpoint | Plume CSV API |
| Target Gas | CH₄ (Methane) |
| Sorting | published_desc |
| Page Size | 500 records |
| Target Sector | Oil & Gas |
| Sector Classification | IPCC 1B2 |


-----------------------------------------------------------------------------

## 3. Architecture

The following architecture illustrates the overall design of MethaneWatch

![MethaneWatch Architecture](ScreenShoot/system_arch.jpg)


---------------------------------------------------------------------------------

## 4. Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Data Source | Carbon Mapper API | Provides real-world methane plume observations |
| Programming Language | Python | API extraction and incremental ingestion |
| Data Warehouse | Google BigQuery | Cloud storage for raw and analytical datasets |
| Data Transformation | dbt Cloud | Data preparation, modeling, and testing |
| Orchestration | Apache Airflow | Workflow scheduling and execution |
| Containerization | Docker & Docker Compose | Containerized execution environment |
| Python Testing | pytest | Automated testing of Python code |
| Code Quality | Ruff | Linting and code formatting |
| CI/CD | GitHub Actions | Automated testing and code quality checks |
| Notifications | Gmail SMTP | Automated failure notifications |
| Visualization | Looker Studio | Interactive analytical dashboards |

---

## 5. Project Structure

The repository is organized into the following structure:

```text
MethaneWatch/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── airflow/
│   ├── dags/
│   │   └── methane_ingestion_dag.py
│   └── Dockerfile
│
├── scripts/
│   └── carbon_mapper_ingestion.py
│
├── tests/
│   ├── test_data_quality.py
│   └── test_ingestion.py
│
├── dbt_file/
│   ├── ScreenShoot/
│   ├── gold_emissions_by_country.sql
│   ├── gold_emissions_by_location.sql
│   ├── gold_emissions_over_time.sql
│   ├── sources.yml
│   ├── stg_carbon_mapper_oil_gas.sql
│   └── stg_carbon_mapper_oil_gas.yml
│
├── ScreenShoot/
│   ├── BigQuery/
│   ├── airflow.png
│   ├── system_arch.jpg
│   └── test.png
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── pyproject.toml
├── dashboard.png
├── data_eng.ipynb
├── .gitignore
└── README.md
```

---

## 6. Data Flow

MethaneWatch follows a structured data flow from the source API to the final analytical dashboard.

1. **Data Extraction:** Python retrieves methane plume observations from the Carbon Mapper API.
2. **Incremental Loading:** The ingestion process identifies existing plume IDs and processes new records to avoid duplicate ingestion.
3. **Raw Data Storage:** Extracted records are loaded into the Bronze table in Google BigQuery.
4. **Data Transformation:** dbt Cloud prepares and filters the data through a staging model.
5. **Analytical Modeling:** The processed data is transformed into Gold models for country, time, and location analysis.
6. **Visualization:** Looker Studio connects to the analytical datasets to present interactive insights.

---

## 7. Getting Started

steps to set up the project locally

### Prerequisites

- Git
- Python
- Docker Desktop
- Google Cloud account
- Google Cloud Service Account with the required BigQuery permissions
- dbt Cloud account
- Looker Studio access

### 1. Clone the Repository

```bash
git clone https://github.com/Naseem-jabri/MethaneWatch.git
cd MethaneWatch
```

### 2. Configure Environment Variables

Create a local `.env` file using the project's environment configuration template.

The file contains the required Airflow SMTP configuration for email notifications.

Example SMTP settings:

```env
AIRFLOW__SMTP__SMTP_HOST=smtp.gmail.com
AIRFLOW__SMTP__SMTP_PORT=587
AIRFLOW__SMTP__SMTP_STARTTLS=True
AIRFLOW__SMTP__SMTP_SSL=False
AIRFLOW__SMTP__SMTP_USER=YOUR_EMAIL
AIRFLOW__SMTP__SMTP_PASSWORD=YOUR_GOOGLE_APP_PASSWORD
AIRFLOW__SMTP__SMTP_MAIL_FROM=YOUR_EMAIL
```

Use a Google App Password for SMTP authentication.


### 3. Configure Google Cloud Credentials

1. Create a Google Cloud project.
2. Enable the BigQuery API.
3. Create a Service Account with the required BigQuery permissions.
4. Download its JSON key.
5. Place the key in the expected local secrets directory.

The Docker configuration mounts the service account credentials into the container.

### 4. Build and Start the Airflow Container

From the project root directory

```bash
docker compose up -d --build airflow
```

Check the running services:

```bash
docker compose ps
```

View Airflow logs:

```bash
docker compose logs -f airflow
```

### 5. Access Airflow

Open the Airflow web interface

http://localhost:8081

The project uses the following DAG

`methane_carbon_mapper_ingestion`

Trigger the DAG to execute the incremental ingestion workflow

### 6. Configure dbt Cloud

Use the dbt Cloud interface to run the necessary models and tests 
after connecting the dbt project to the configured BigQuery environment
### 7. Access the Dashboard

Open the Looker Studio dashboard to explore the processed methane emissions data

---

## 8. dbt Transformations

dbt Cloud is used to prepare and transform the raw data into analytical datasets

The project uses a staging model followed by Gold analytical models

### Staging Model

### Gold Models

| Model | Description |
|---|---|
| `gold_emissions_by_country` | Analyzes methane emissions by country. |
| `gold_emissions_over_time` | Analyzes methane emissions over time. |
| `gold_emissions_by_location` | Analyzes methane emissions by geographic location. |

### Data Quality Tests

The dbt tests include

- `not_null` checks for plume identifiers.
- `unique` checks to prevent duplicate plume IDs.
- Gas validation for CH₄ records.
- Sector validation for Oil & Gas records (IPCC 1B2).

![MethaneWatch Architecture](dbt_file/ScreenShoot/command_all.png)

---

## 9. Dashboard

The project visualizes the analytical datasets generated by BigQuery using **Google Looker Studio**.

The dashboard offers a dynamic picture of methane emissions from various analytical angles:

- Country-level emissions analysis
- Emissions trends over time
- Geographic distribution of methane plumes
- Key metrics and summary indicators

### Dashboard Preview

![MethaneWatch Dashboard](dashboard.png)

---

## 10. Airflow Orchestration & Monitoring

Apache Airflow is used to automate and orchestrate the incremental data ingestion workflow

Airflow operates within a Docker container, giving the pipeline a consistent execution environment
### DAG Configuration

| Configuration | Value |
|---|---|
| DAG ID | `methane_carbon_mapper_ingestion` |
| Task ID | `run_incremental_ingestion` |
| Schedule | Daily at 06:00 UTC |
| Saudi Arabia Time | 09:00 AM |
| Operator | BashOperator |
| Execution Script | `carbon_mapper_ingestion.py` |
| Retries | 1 |
| Retry Delay | 5 minutes |

### Monitoring & Failure Notifications

The workflow includes

- Automatic task retries when execution fails
- Email notifications through Gmail SMTP
- Failure alerts after the configured retry attempts are exhausted
- Airflow UI monitoring for DAG and task execution status

These features help monitor pipeline reliability and identify execution failures

---

## 11. Testing & CI

To increase dependability and maintainability, the project incorporates automated testing and code quality checks

### Python Testing

`pytest` is used to execute automated tests for the ingestion code.

### Code Quality

Ruff is used for

- Python linting
- Code formatting checks

### GitHub Actions

code changes are pushed to the repository, GitHub Actions automatically performs the predefined quality checks and tests

The verified CI run completed with

- Ruff checks passed
- Ruff formatting check passed
- pytest: 9 tests passed
![MethaneWatch test](ScreenShoot/test.png)
---

## 12. Data Validation Results

The BigQuery Bronze table was validated after a successful Airflow ingestion run

| Metric | Result |
|---|---:|
| Total Records | 41,729 |
| Unique Plume IDs | 41,729 |
| Duplicate Plume IDs | 0 |
| Latest Published Observation | 2026-12-27 |

These values represent the validation snapshot recorded on December 27, 2026, and may change as new data is ingested

----------------------------------------------------

## 13. What This Project Demonstrates

| Skill | Implementation |
|---|---|
| API Integration | Extracting real-world data from Carbon Mapper |
| Python Development | Building an automated ingestion script |
| Incremental Data Loading | Processing new records and avoiding duplicate ingestion |
| Data Warehousing | Storing raw data in Google BigQuery |
| Data Transformation | Building staging and Gold models using dbt |
| Workflow Orchestration | Scheduling and executing workflows with Apache Airflow |
| Containerization | Running services using Docker and Docker Compose |
| Data Quality | Implementing dbt tests and Python unit tests |
| Code Quality | Applying Ruff linting and formatting |
| CI/CD | Automating checks through GitHub Actions |
| Monitoring | Configuring retries and email failure notifications |
| Data Visualization | Building interactive dashboards using Looker Studio |

-----------------------------------------------------------------------


**MethaneWatch — Turning methane observations into actionable data insights.**
