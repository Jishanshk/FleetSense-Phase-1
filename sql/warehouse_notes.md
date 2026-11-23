# Warehouse tables

- `trips`: validated records plus duration and airport classification.
- `hourly_demand`: pickup date/hour/zone/airport type and trip count.
- `zone_summary`: pickup zone and airport type, trips, fare revenue, average fare, average duration.

Tables are built by `pipeline/build_warehouse.py` from validated Parquet.
