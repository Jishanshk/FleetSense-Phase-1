# FleetSense Phase 1 - Kestrel Gate Transfers

## Project Overview

FleetSense is a data foundation and operations analytics project developed for Kestrel Gate Transfers as part of Phase 1 of the Data Science & Analytics internship.

The project uses NYC Yellow Taxi trip records from January to December 2025 to build a repeatable data pipeline, validate trip records, organize analytical data in DuckDB, analyze operational demand and revenue-related metrics, and present results through an interactive Streamlit dashboard.

## Objectives

- Ingest monthly 2025 Yellow Taxi trip data.
- Validate records and separate invalid records with rejection reasons.
- Store cleaned and quarantined data separately.
- Build an analytical warehouse using DuckDB and Parquet.
- Analyze hourly demand, zone-level activity and airport-related trips.
- Calculate and compare revenue-related measures for CR-1.
- Present operational findings through an interactive dashboard.
- Develop practical, evidence-based business recommendations.

## Dataset and Sources

- Source: NYC TLC Yellow Taxi Trip Records
- Period: January 2025 - December 2025
- Format: Parquet
- Zone reference: NYC TLC Taxi Zone Lookup dataset

## Airport Classification

The client-defined airport zone IDs are:

| Zone ID | Airport |
|---|---|
| 1 | Newark Airport (EWR) |
| 132 | JFK Airport |
| 138 | LaGuardia Airport |

These IDs were verified against the official NYC TLC Taxi Zone Lookup dataset.

A trip is classified as airport-related when either its pickup zone or drop-off zone belongs to `{1, 132, 138}`. Classification is therefore based on the complete trip, not pickup location alone.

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
|-- dashboard/
|   |-- app.py
|-- docs/
|-- metrics/
|-- pipeline/
|   |-- ingest.py
|   |-- validate.py
|   |-- build_warehouse.py
|   |-- incremental_load.py
|   |-- schema_validation.py
|-- sql/
|-- tests/
|-- data/
|   |-- raw/
|   |--