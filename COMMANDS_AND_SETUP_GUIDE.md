# MethaneWatch --- Commands & Setup Guide

This document records the commands and setup workflow used while
building and operating MethaneWatch on Windows with Docker Desktop,
Google BigQuery, dbt Cloud, and Apache Airflow.

> **Accuracy note:** Commands explicitly recovered from the project work
> are marked **Used**. Where the original interaction was performed
> through a web console (Google Cloud Console, BigQuery UI, or dbt
> Cloud), the steps are documented as UI workflows rather than inventing
> terminal commands. Replace placeholders with your own local values.
> Never commit credentials, `.env`, or service-account JSON files.

## 1. Project Environment

  ---------------------------------------------------------------------------------------
  Item                                Value
  ----------------------------------- ---------------------------------------------------
  Local project directory             `C:\Users\ِ A\Desktop\MethaneWatch`

  Docker version recorded             Docker 29.4.3

  Docker Compose version recorded     v5.1.3

  Airflow version                     2.10.5

  Airflow container                   `methane-airflow`

  Compose service                     `airflow`

  Airflow UI                          `http://localhost:8081`

  Container webserver port            `8080`

  Host port mapping                   `8081:8080`

  GCP project                         `methane-monitoring-518319`

  BigQuery dataset                    `methane_monitoring`

  dbt target dataset                  `dbt_dev`

  Airflow DAG ID                      `methane_carbon_mapper_ingestion`

  DAG file in container               `/opt/airflow/dags/methane_ingestion_dag.py`

  Ingestion script in container       `/opt/airflow/scripts/carbon_mapper_ingestion.py`
  ---------------------------------------------------------------------------------------

Open Windows Command Prompt (CMD) and move to the project directory
before running the commands below:

``` cmd
cd /d "C:\Users\ِ A\Desktop\MethaneWatch"
```

**What it does:** Changes the current working directory to the
MethaneWatch project folder. Docker Compose commands should be run from
the directory containing `docker-compose.yml`, unless a Compose file
path is supplied explicitly.

## 2. Initial Docker Setup

### 2.1 Check Docker installation

**Used:**

``` cmd
docker --version
docker compose version
```

**What they do:** - `docker --version` prints the installed Docker CLI
version. - `docker compose version` prints the installed Docker Compose
version.

### 2.2 Correct Windows file extensions

During the initial setup, Windows had saved several configuration files
with an extra `.txt` extension. These files were renamed:

**Used:**

``` cmd
ren .gitignore.txt .gitignore
ren docker-compose.yml.txt docker-compose.yml
ren Dockerfile.txt Dockerfile
ren requirements.txt.txt requirements.txt
```

**What it does:** Renames the files so Docker and Git can recognize
their expected filenames. The `ren` command does not change file
contents.

### 2.3 Build the ingestion image

**Used:**

``` cmd
docker compose build
```

**What it does:** Builds the image defined by the Compose configuration.
The initial ingestion Dockerfile used `python:3.11-slim` and installed
the Python dependencies from `requirements.txt`.

The project also used an Airflow-specific Dockerfile at
`airflow/Dockerfile` for the Airflow service.

### 2.4 Start services

**Used during project operation:**

``` cmd
docker compose up -d
```

**What it does:** Creates and starts the services defined in
`docker-compose.yml` in detached/background mode.

To rebuild images before starting:

``` cmd
docker compose up -d --build
```

**What it does:** Builds or rebuilds the required images, then creates
and starts the services in the background.

To start only the Airflow service:

``` cmd
docker compose up -d airflow
```

To check service status:

``` cmd
docker compose ps
```

**Expected Airflow mapping:** `0.0.0.0:8081->8080/tcp`.

## 3. Daily Docker Operations

Run these commands from the project root.

### 3.1 Check running containers

``` cmd
docker compose ps
```

Shows the Compose services, container names, status, and published
ports.

### 3.2 View Airflow logs

``` cmd
docker compose logs airflow
```

Displays the service logs.

``` cmd
docker compose logs --tail=100 airflow
```

Displays only the latest 100 lines.

``` cmd
docker compose logs -f airflow
```

Follows the logs continuously. Press `Ctrl+C` to stop following logs;
this does not stop the container.

### 3.3 Stop the project safely

**Used:**

``` cmd
docker compose stop
```

Stops the running Compose containers without removing the containers or
their stored container data.

To stop only Airflow:

``` cmd
docker compose stop airflow
```

### 3.4 Start the stopped project again

**Used:**

``` cmd
docker compose start
```

Starts previously created, stopped containers.

To start only Airflow:

``` cmd
docker compose start airflow
```

Then verify:

``` cmd
docker compose ps
```

Open the Airflow UI at:

`http://localhost:8081`

### 3.5 Restart a service

``` cmd
docker compose restart airflow
```

Restarts the existing Airflow container. This does not rebuild the image
or apply changed Dockerfile build instructions.

If the Dockerfile or image dependencies changed, use:

``` cmd
docker compose up -d --build airflow
```

### 3.6 Stop and remove containers

``` cmd
docker compose down
```

Stops and removes the Compose containers and network. Named volumes are
not removed unless `-v` is supplied. This command was not required for
the normal stop/start workflow documented above.

**Important:** Do not use `docker compose down -v` as a routine shutdown
command. The `-v` option removes Compose-managed named volumes and can
delete persisted data.

## 4. Running Commands Inside the Airflow Container

`docker compose exec` runs a command inside an already running service
container.

### 4.1 Open a shell

``` cmd
docker compose exec airflow bash
```

Opens a Bash shell inside the Airflow container. Type `exit` to leave
the shell.

### 4.2 Check Airflow version

``` cmd
docker compose exec airflow airflow version
```

Prints the Airflow version installed in the container.

### 4.3 List available DAGs

**Used:**

``` cmd
docker compose exec airflow airflow dags list
```

Lists the DAGs detected by Airflow. The project DAG should appear as:

`methane_carbon_mapper_ingestion`

### 4.4 List DAG runs

**Used:**

``` cmd
docker compose exec airflow airflow dags list-runs -d methane_carbon_mapper_ingestion
```

Lists the historical runs and their states, such as `success`, `failed`,
`queued`, or `running`.

### 4.5 Check the scheduler heartbeat

**Used:**

``` cmd
docker compose exec airflow airflow jobs check --job-type SchedulerJob
```

Checks whether Airflow has a live scheduler job. A healthy result
reported during troubleshooting was:

`Found one alive job.`

If the result is `No alive jobs found`, inspect the service logs and
scheduler process before starting another scheduler. Do not repeatedly
launch scheduler processes without checking the existing process list.

### 4.6 Inspect running processes

**Used:**

``` cmd
docker compose top airflow
```

Displays the processes running inside the Airflow service container.

### 4.7 Inspect task logs

Example command used to inspect a task attempt:

``` cmd
docker compose exec airflow bash -c "find /opt/airflow/logs -type f -name '*.log'"
```

**What it does:** Lists Airflow log files, including DAG task-attempt
logs and scheduler logs.

To read a specific task log, use the exact path printed by the `find`
command:

``` cmd
docker compose exec airflow bash -c "cat '/opt/airflow/logs/dag_id=methane_carbon_mapper_ingestion/run_id=YOUR_RUN_ID/task_id=run_incremental_ingestion/attempt=1.log'"
```

Replace `YOUR_RUN_ID` with the actual run ID. Do not copy an example run
ID from this guide as a permanent value.

## 5. Airflow DAG Scheduling

The project DAG is:

-   **DAG ID:** `methane_carbon_mapper_ingestion`
-   **Task ID:** `run_incremental_ingestion`
-   **DAG file:** `airflow/dags/methane_ingestion_dag.py`
-   **Task operator:** `BashOperator`
-   **Script executed:**
    `/opt/airflow/scripts/carbon_mapper_ingestion.py`
-   **Schedule:** `0 6 * * *`
-   **Timezone used by Airflow:** UTC
-   **Saudi Arabia schedule:** 09:00 AM (UTC+3)
-   **Retries:** 1
-   **Retry delay:** 5 minutes

The schedule expression:

``` python
schedule="0 6 * * *"
```

means that Airflow schedules the DAG daily at 06:00 UTC (09:00 in Saudi
Arabia).

The task command in the DAG is:

``` python
bash_command="python /opt/airflow/scripts/carbon_mapper_ingestion.py",
```

The command runs the Python ingestion script from inside the Airflow
container.

### Trigger a run

The DAG was triggered manually from the Airflow web interface:

1.  Open `http://localhost:8081`.
2.  Find `methane_carbon_mapper_ingestion`.
3.  Ensure the DAG is unpaused.
4.  Select **Trigger DAG**.
5.  Open the run and inspect the task state and logs.

The DAG is also configured for its daily schedule. Airflow must be
running for scheduled runs to be created and executed.

## 6. BigQuery Setup and Connection

### 6.1 Google Cloud project and dataset

The project used the following BigQuery resources:

  Resource                    Name
  --------------------------- ------------------------------------
  Google Cloud project ID     `methane-monitoring-518319`
  BigQuery dataset            `methane_monitoring`
  Bronze table                `bronze_carbon_mapper_api`
  Incremental staging table   `bronze_carbon_mapper_api_staging`
  dbt development dataset     `dbt_dev`

The BigQuery setup was performed through Google Cloud Console / BigQuery
rather than through a single local terminal command.

The setup workflow was:

1.  Open Google Cloud Console: https://console.cloud.google.com/
2.  Select project `methane-monitoring-518319`.
3.  Open BigQuery: https://console.cloud.google.com/bigquery
4.  Create or select the `methane_monitoring` dataset.
5.  Create a Google Cloud Service Account with the permissions required
    to write to the target BigQuery dataset and run the required jobs.
6.  Create/download a JSON key for local development.
7.  Store the key locally under the project's `secrets` directory.
8.  Keep the key out of Git version control.

### 6.2 Credentials used by the container

The Airflow and ingestion configuration used the environment variable:

``` text
GOOGLE_APPLICATION_CREDENTIALS=/run/secrets/gcp-key.json
```

This is the path **inside the container**, not the Windows host path.

The Docker configuration mounted the local service-account key into the
container at `/run/secrets/gcp-key.json`. The exact host-side mount
source is defined in `docker-compose.yml`.

Never paste or commit the service-account JSON contents.

### 6.3 BigQuery tables

The main ingestion target was:

``` text
methane-monitoring-518319.methane_monitoring.bronze_carbon_mapper_api
```

The ingestion script also defined the staging table:

``` text
methane-monitoring-518319.methane_monitoring.bronze_carbon_mapper_api_staging
```

The Python script handled the API extraction and BigQuery load. Its
configuration included:

-   Carbon Mapper endpoint:
    `https://api.carbonmapper.org/api/v1/catalog/plume-csv`
-   Gas filter: `CH4`
-   Sort order: `published_desc`
-   Page size: 500
-   Project ID: `methane-monitoring-518319`
-   Dataset ID: `methane_monitoring`

### 6.4 Validate the BigQuery Bronze table

The following SQL was used to validate the final ingestion result:

``` sql
SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT plume_id) AS unique_plumes,
    MAX(published_at) AS latest_published_at
FROM `methane-monitoring-518319.methane_monitoring.bronze_carbon_mapper_api`;
```

A verified snapshot returned:

  Metric                                                   Result
  ---------------------------- ----------------------------------
  Total records                                            41,729
  Unique plume IDs                                         41,729
  Duplicate plume IDs                                           0
  Latest published timestamp     2026-12-27 19:19:27.468129+00:00

These are historical validation results from the project run, not fixed
values. Later ingestion runs may increase the row count.

## 7. Python Ingestion Commands

The ingestion script is:

`scripts/carbon_mapper_ingestion.py`

The Docker image installs the dependencies declared in
`requirements.txt`. The recorded requirements included:

-   `pandas`
-   `requests`
-   `google-cloud-bigquery`
-   `pyarrow`

### 7.1 Build the image

``` cmd
docker compose build
```

Builds the image using the Docker configuration.

### 7.2 Run the ingestion service

The Compose project includes an `ingestion` service. To run that service
in the background:

``` cmd
docker compose up -d ingestion
```

To inspect its logs:

``` cmd
docker compose logs -f ingestion
```

To run the script through the Airflow DAG, trigger the DAG in Airflow.
The DAG executes the script from the Airflow container.

**Note:** The scheduled Airflow task is the project's automated
execution path. The ingestion service command above is useful when the
Compose service is configured for a standalone run; check
`docker-compose.yml` for its exact command and lifecycle.

## 8. dbt Cloud Setup

dbt was used through **dbt Cloud**; dbt Core was not installed locally
as the project's normal workflow.

### 8.1 BigQuery connection

The dbt Cloud project was connected to the Google BigQuery project:

-   **GCP project:** `methane-monitoring-518319`
-   **Source dataset:** `methane_monitoring`
-   **Development dataset:** `dbt_dev`

The connection and project configuration were managed in the dbt Cloud
web interface:

https://cloud.getdbt.com/

The setup workflow was:

1.  Open dbt Cloud and create/open the MethaneWatch project.
2.  Configure the BigQuery connection and authentication.
3.  Select the Google Cloud project.
4.  Configure the development dataset as `dbt_dev`.
5.  Configure the development environment and credentials.
6.  Save the connection and verify that dbt Cloud can connect to
    BigQuery.

### 8.2 Run dbt models and tests

The models and tests were executed from the dbt Cloud interface. No
local `dbt run` or `dbt test` command is documented here because the
project workflow used dbt Cloud.

The project models included:

  -----------------------------------------------------------------------
  Model                               Purpose
  ----------------------------------- -----------------------------------
  `stg_carbon_mapper_oil_gas`         Staging model that prepares and
                                      filters CH₄ records for the Oil &
                                      Gas sector

  `gold_emissions_by_country`         Country-level analysis

  `gold_emissions_over_time`          Time-based analysis

  `gold_emissions_by_location`        Location-based analysis
  -----------------------------------------------------------------------

The staging model is a dbt model; it should not be described as a
separately implemented Silver warehouse layer in this project.

The dbt tests included: - `not_null` on `plume_id` - `unique` on
`plume_id` - Validation that the gas is `CH4` - Validation that the IPCC
sector is `Oil & Gas (1B2)`

### 8.3 dbt Cloud project reference

The dbt Cloud project was recorded as:

-   Project name: `MethaneWatch`
-   Project ID: `70506183187297`
-   Development environment: `Development` / `DEV`

Open dbt Cloud from the link above and select the MethaneWatch project.

## 9. Airflow SMTP Email Notifications

Airflow email notifications were configured using Gmail SMTP through
environment variables loaded from `.env`.

The configuration keys used were:

``` env
AIRFLOW__SMTP__SMTP_HOST=smtp.gmail.com
AIRFLOW__SMTP__SMTP_PORT=587
AIRFLOW__SMTP__SMTP_STARTTLS=True
AIRFLOW__SMTP__SMTP_SSL=False
AIRFLOW__SMTP__SMTP_USER=YOUR_GMAIL_ADDRESS
AIRFLOW__SMTP__SMTP_PASSWORD=YOUR_GOOGLE_APP_PASSWORD
AIRFLOW__SMTP__SMTP_MAIL_FROM=YOUR_GMAIL_ADDRESS
```

The DAG's `default_args` included the recipient and failure behavior:

``` python
"email": ["YOUR_GMAIL_ADDRESS"],
"email_on_failure": True,
"email_on_retry": False,
"retries": 1,
"retry_delay": timedelta(minutes=5),
```

The password must be a Google App Password, not the regular Gmail
account password. The actual `.env` file and App Password must never be
committed.

### Verify SMTP configuration inside the container

**Used:**

``` cmd
docker compose exec airflow airflow config get-value smtp smtp_host
docker compose exec airflow airflow config get-value smtp smtp_port
docker compose exec airflow airflow config get-value email email_backend
```

Verified values:

``` text
smtp.gmail.com
587
airflow.utils.email.send_email_smtp
```

The email alert was tested by temporarily making the task fail, allowing
the configured retry to run, and confirming that the failure email
arrived. The task command was then restored to the real Python ingestion
command.

## 10. Airflow Database Backup and Recovery

The project used SQLite for the Airflow metadata database:

``` text
sqlite:////opt/airflow/airflow.db
```

The host backup file was stored at:

``` text
./airflow/airflow.db
```

The following recovery sequence was used when the Airflow container
needed to be recreated while preserving its metadata database.

**Used:**

``` cmd
docker compose stop airflow
docker cp methane-airflow:/opt/airflow/airflow.db ./airflow/airflow.db
docker compose create --force-recreate airflow
docker cp ./airflow/airflow.db methane-airflow:/opt/airflow/airflow.db
docker compose start airflow
docker compose ps
```

**What each command does:**

1.  `docker compose stop airflow` --- stops Airflow cleanly.
2.  `docker cp ... ./airflow/airflow.db` --- copies the metadata
    database from the container to the host as a backup.
3.  `docker compose create --force-recreate airflow` --- recreates the
    Airflow container from the Compose configuration without starting
    it.
4.  `docker cp ./airflow/airflow.db ...` --- copies the saved database
    into the recreated container.
5.  `docker compose start airflow` --- starts the recreated container.
6.  `docker compose ps` --- checks the container status and port
    mapping.

### 10.1 SQLite database permissions

After restoring the database, Airflow reported a read-only database
error. The file ownership and permissions were corrected using:

**Used:**

``` cmd
docker compose exec -u root airflow chown airflow:root /opt/airflow/airflow.db
docker compose exec -u root airflow chmod 664 /opt/airflow/airflow.db
```

**What they do:** - `chown airflow:root` changes the database file owner
to the Airflow user and group. - `chmod 664` grants read/write
permission to the owner and group, and read permission to others.

Then the DAG list was checked:

``` cmd
docker compose exec airflow airflow dags list
```

**Important:** This recovery procedure was specific to the SQLite
container setup used in this project. Back up the database before
recreating the container. Do not delete the database or use
`docker compose down -v` as a troubleshooting shortcut.

## 11. Troubleshooting and Useful Commands

### Check the Airflow container

``` cmd
docker compose ps
docker compose logs --tail=100 airflow
docker compose top airflow
```

### Check Airflow database configuration

``` cmd
docker compose exec airflow airflow config get-value database sql_alchemy_conn
```

Expected project configuration:

``` text
sqlite:////opt/airflow/airflow.db
```

### Check executor and parallelism

``` cmd
docker compose exec airflow airflow config get-value core executor
docker compose exec airflow airflow config get-value core parallelism
```

The project logs showed `SequentialExecutor`. With SQLite, Airflow also
logged that parallelism was limited to one.

### Inspect database files

``` cmd
docker compose exec airflow bash -c "ls -la /opt/airflow/airflow.db*"
```

### Check scheduler status

``` cmd
docker compose exec airflow airflow jobs check --job-type SchedulerJob
```

If the scheduler is not alive, inspect logs and process state first.
During troubleshooting a scheduler was launched manually with:

``` cmd
docker compose exec -d airflow airflow scheduler
```

This starts a detached scheduler process inside the running container.
It was used as a troubleshooting action, not as the normal startup
instruction. The normal project startup was through the Airflow
service's Compose configuration. Avoid launching multiple scheduler
processes.

### Check task run history

``` cmd
docker compose exec airflow airflow dags list-runs -d methane_carbon_mapper_ingestion
```

## 12. Code Quality and Automated Tests

The project used Ruff and pytest.

### Ruff lint

``` cmd
python -m ruff check scripts airflow/dags
```

Checks Python files for lint issues.

To automatically apply supported fixes:

``` cmd
python -m ruff check scripts airflow/dags --fix
```

### Ruff formatting check

``` cmd
python -m ruff format --check scripts airflow/dags
```

Checks whether files already match Ruff's formatting rules.

To format files:

``` cmd
python -m ruff format scripts airflow/dags
```

### pytest

``` cmd
python -m pytest
```

Runs the Python test suite. The verified CI run completed with 9 tests
passed.

## 13. Git Commands Used for Version Control

The project repository is:

https://github.com/Naseem-jabri/MethaneWatch

The initial Git commit was created with:

``` cmd
git add .
git commit -m "Initial commit: MethaneWatch data engineering pipeline"
```

To inspect the working tree:

``` cmd
git status
```

To stage later changes:

``` cmd
git add .
```

To commit later changes:

``` cmd
git commit -m "Update project documentation"
```

To push the current branch:

``` cmd
git push
```

Before staging, verify that `.env`, `secrets/`, service-account JSON
files, database files, and Airflow logs are excluded by `.gitignore`.

## 14. Important Safety Notes

-   Never commit `.env`, Gmail App Passwords, service-account JSON
    files, or other credentials.
-   Keep the local `secrets` directory out of Git.
-   Do not use `docker compose down -v` as a normal stop command.
-   Back up `/opt/airflow/airflow.db` before recreating the Airflow
    container in this SQLite-based setup.
-   `docker compose stop` and `docker compose start` are the preferred
    normal shutdown and startup commands for existing containers.
-   Use `docker compose up -d --build` when the image needs rebuilding.
-   The Airflow UI is available locally at `http://localhost:8081` while
    the container is running.
-   dbt Cloud is operated through its web interface in this project; do
    not assume dbt Core is installed locally.

## 15. Official Tool Links

  -------------------------------------------------------------------------------------------
  Tool                                Link
  ----------------------------------- -------------------------------------------------------
  Carbon Mapper                       https://carbonmapper.org/

  Carbon Mapper Plume CSV API         https://api.carbonmapper.org/api/v1/catalog/plume-csv

  Google Cloud Console                https://console.cloud.google.com/

  BigQuery                            https://console.cloud.google.com/bigquery

  dbt Cloud                           https://cloud.getdbt.com/

  Apache Airflow                      https://airflow.apache.org/

  Docker Desktop                      https://www.docker.com/products/docker-desktop/

  GitHub Repository                   https://github.com/Naseem-jabri/MethaneWatch
  -------------------------------------------------------------------------------------------

------------------------------------------------------------------------

**End of MethaneWatch Commands & Setup Guide**
