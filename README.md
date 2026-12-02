
# FleetSense Phase 1 â€” Kestrel Gate Transfers

## Project Overview

FleetSense is a data foundation and operations analytics project developed for Kestrel Gate Transfers as part of Phase 1 of the Data Science & Analytics internship.

The project uses NYC Yellow Taxi trip data to build a reliable data pipeline, validate trip records, organize data in a DuckDB warehouse, analyze operational demand patterns, and present useful insights through an interactive dashboard.

## Objectives

- Build a repeatable pipeline for ingesting monthly taxi trip data.
- Validate incoming records and separate invalid records with rejection reasons.
- Maintain clean datasets for reliable analysis.
- Build an analytical warehouse using DuckDB and Parquet.
- Analyze trip demand, revenue-related metrics, time patterns and zone-level performance.
- Identify airport and non-airport trip patterns.
- Build an interactive operations dashboard.
- Provide practical recommendations based on data.

## Dataset

- Source: NYC TLC Yellow Taxi Trip Records
- Period: January 2025 â€“ December 2025
- Data format: Parquet
- Zone lookup: NYC Taxi Zone lookup dataset

## Airport Classification

For the project analysis, trips associated with the client-defined airport zones are classified as airport-related trips.

Airport zone IDs:
- 1
- 132
- 138

A trip is classified as airport-related when either the pickup or drop-off zone matches one of the defined airport zones.

Airport and non-airport demand are separated in the analytical outputs.

## Technology Stack

- Python
- DuckDB
- Pandas
- Parquet
- SQL
- Streamlit
- Git and GitHub

## Project Structure

```text
FleetSense_starter/
â”‚
â”œâ”€â”€ dashboard/
â”‚   â””â”€â”€ app.py
â”‚
â”œâ”€â”€ docs/
â”‚
â”œâ”€â”€ metrics/
â”‚
â”œâ”€â”€ pipeline/
â”‚   â”œâ”€â”€ ingest.py
â”‚   â”œâ”€â”€ validate.py
â”‚   â””â”€â”€ build_warehouse.py
â”‚
â”œâ”€â”€ sql/
â”‚
â”œâ”€â”€ tests/
â”‚
â”œâ”€â”€ data/
â”‚   â”œâ”€â”€ raw/
â”‚   â”œâ”€â”€ clean/
â”‚   â”œâ”€â”€ quarantine/
â”‚   â””â”€â”€ warehouse/
â”‚
â”œâ”€â”€ requirements.txt
â”œâ”€â”€ Makefile
â”œâ”€â”€ .gitignore
â””â”€â”€ README.md
```

## Data Pipeline

### 1. Ingestion

Monthly Yellow Taxi Parquet files are downloaded and stored locally.

The ingestion process is designed to reuse existing downloaded files to avoid unnecessary downloads.

### 2. Validation

The validation pipeline checks trip records for data quality issues, including:

- Invalid trip duration
- Missing or invalid fare values
- Missing pickup or drop-off zones
- Invalid trip distances
- Data quality issues recorded with rejection reasons

Validated records are stored separately from quarantined records.

### 3. Warehouse

DuckDB is used to organize the cleaned trip data and analytical outputs.

Current warehouse tables:

- `trips`
- `hourly_demand`
- `zone_summary`

### 4. Analysis

The analysis focuses on:

- Hourly trip demand
- Monthly trends
- Day-of-week patterns
- Zone-level demand
- Airport versus non-airport operations
- Revenue-related metrics
- Operational patterns and anomalies

### 5. Dashboard

The project uses Streamlit to develop an interactive dashboard for exploring trip demand and operational data.

Dashboard development includes date filtering, zone-level analysis, demand patterns and analytical summaries.

## Local Setup

### Requirements

- Python 3.11 or higher
- Git

### Installation

Clone the repository:

```bash
git clone <repository-url>
cd FleetSense_starter
```

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate the environment:

```powershell
.venv\Scripts\Activate
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

## Running the Pipeline

### Download Data

```powershell
python -m pipeline.ingest --months 2025-01 2025-02 2025-03 2025-04 2025-05 2025-06 2025-07 2025-08 2025-09 2025-10 2025-11 2025-12
```

### Validate Data

```powershell
python -m pipeline.validate
```

### Build Warehouse

```powershell
python -m pipeline.build_warehouse
```

### Run Dashboard

```powershell
python -m streamlit run dashboard/app.py
```

## Data Quality Summary

The validation pipeline processes monthly source files and separates valid records from quarantined records.

| Metric | Value |
|---|---:|
| Total input records | 48,722,602 |
| Validated clean records | 44,186,070 |
| Quarantined records | 4,536,532 |
| Clean data rate | ~90.69% |

The input, clean and quarantine counts are reconciled during monthly validation.

## Development Status

### Completed
- [x] Project environment setup
- [x] Download and process 2025 Yellow Taxi data
- [x] Monthly data ingestion pipeline
- [x] Incremental loading and duplicate prevention
- [x] Data schema and quality validation
- [x] Clean and quarantine outputs
- [x] DuckDB warehouse foundation
- [x] Hourly demand table
- [x] Zone summary table
- [x] Airport zone mapping verification
- [x] CR-1 revenue calculations and automated tests
- [x] Dashboard implementation

### Remaining
- [ ] Final metric definitions and documentation review
- [ ] Complete seasonality and zone analysis
- [ ] Verify dashboard outputs and capture screenshots
- [ ] Dashboard deployment
- [ ] Final 25–30 page analytical report
- [ ] Three business recommendations
- [ ] Release notes and project runbook
- [ ] Final project review and presentation
## Data Storage

Raw data, cleaned data, quarantined records and warehouse files are stored locally and excluded from Git version control.

## Project Scope

This project is developed for the Phase 1 operations analytics requirements of Kestrel Gate Transfers using NYC Yellow Taxi data.

