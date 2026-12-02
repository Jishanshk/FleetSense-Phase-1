# CR-1 - Revenue with and without tolls/surcharges

**Request:** Report revenue with and without tolls and surcharges, and the difference per zone.

## Implementation

The analysis uses the validated 2025 Yellow Taxi dataset in DuckDB. Two reporting measures are compared:

- **Revenue without additional components:** `fare_amount + tip_amount`
- **Revenue inclusive:** Fare, tip, tolls, taxes, extras and applicable surcharges/fees, calculated from available component columns.

The difference between these measures represents the additional components included in the inclusive calculation.

## Overall comparison

| Trip category | Trips | Revenue without additional components | Additional components |
|---|---:|---:|---:|
| Airport | 3,918,096 | $263,486,598.98 | $48,113,665.62 |
| Non-airport | 40,267,974 | $757,491,657.25 | $208,280,036.43 |

Airport-category trips account for approximately 8.87% of validated trips. The average additional components per trip were $12.28 for airport-category trips and $5.17 for non-airport trips.

## Zone-level analysis

The warehouse query groups trips by pickup zone and airport classification, retaining groups with at least 10,000 trips.

- Zone 138 (Airport) recorded approximately $19.85 million in additional components across 1,225,223 trips.
- Zone 132 (Airport) recorded approximately $17.65 million in additional components across 1,880,385 trips.
- Zone 161 (Non-airport) recorded approximately $11.24 million in additional components.
- Zone 237 (Non-airport) recorded approximately $10.88 million in additional components.

Zone 138 (Airport) recorded approximately $16.20 in additional components per trip in this grouping.

The results are saved in `data/warehouse/cr1_zone_revenue.csv`.

Zone names and the airport classification should be verified against the official TLC zone lookup before final reporting.

## Revenue reconciliation

The calculated sum of revenue components was compared with the original `total_amount` field.

The comparison identified differences in a number of records. The source `total_amount` was retained without modification, and the calculated component total was kept separate.

Further investigation and reconciliation details are documented in `docs/revenue_reconciliation.md`.

## Reporting decision

- Keep fare + tip as a separate reporting measure.
- Keep calculated inclusive revenue as a separate measure.
- Do not force calculated component revenue to match the source `total_amount`.
- Clearly document the components included in each measure.
- Show airport and non-airport categories separately.

## Limitations

The airport classification is based on whether either pickup or drop-off zone belongs to the provisional airport zone set `{1, 132, 138}`.

The additional-components measure includes taxes, extras, fees, tolls and surcharges; it should not be interpreted as profit, net earnings or tolls alone.

The zone analysis excludes groups with fewer than 10,000 trips. Zone names, lookup verification and dashboard integration remain pending.
