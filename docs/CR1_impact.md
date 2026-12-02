# CR-1 - Revenue with and without Additional Components

## 1. Business Request

The CR-1 requirement is to report revenue with and without tolls and surcharges, including the difference across airport and non-airport categories and individual pickup zones.

## 2. Data and Methodology

The analysis uses validated 2025 NYC Yellow Taxi trip records stored in the DuckDB analytical warehouse.

Two reporting measures are compared:

- Revenue excluding additional components: `fare_amount + tip_amount`
- Calculated inclusive revenue: fare, tip, tolls, taxes, extras and applicable surcharges and fees.

Additional components are calculated as:

`Calculated inclusive revenue - Revenue excluding additional components`

Missing component values are treated as zero. Calculated inclusive revenue is maintained separately from the original source `total_amount` field.

## 3. Overall Airport and Non-Airport Comparison

| Trip category | Trips | Revenue excluding additional components | Additional components | Calculated inclusive revenue |
|---|---:|---:|---:|---:|
| Airport | 3,918,096 | $263,486,598.98 | $48,113,665.62 | $311,600,264.60 |
| Non-airport | 40,267,974 | $757,491,657.25 | $208,280,036.43 | $965,771,693.68 |
| Total | 44,186,070 | $1,020,978,256.23 | $256,393,702.05 | $1,277,371,958.28 |

Airport-category trips account for approximately 8.87% of validated trips.

Average additional components per trip:
- Airport: approximately $12.28
- Non-airport: approximately $5.17

These averages describe calculated additional components, not profit or driver earnings.

## 4. Airport Classification

The client-defined airport zone IDs are `{1, 132, 138}`.

They were verified against the official NYC TLC Taxi Zone Lookup dataset.

| Zone ID | Airport |
|---|---|
| 1 | Newark Airport (EWR) |
| 132 | JFK Airport |
| 138 | LaGuardia Airport |

A trip is classified as airport-related when either its pickup or drop-off zone belongs to this set.

## 5. Zone-Level Analysis

The zone-level warehouse analysis groups trips by pickup zone and airport classification, retaining groups with at least 10,000 trips.

| Pickup zone | Classification | Trips | Additional components |
|---|---|---:|---:|
| 138 | Airport | 1,225,219 | $19,851,367.16 |
| 132 | Airport | 1,880,382 | $17,650,479.32 |
| 161 | Airport | 63,577 | $962,667.70 |
| 161 | Non-airport | 1,882,672 | $11,241,695.21 |
| 237 | Airport | 21,229 | $281,663.77 |
| 237 | Non-airport | 1,977,533 | $10,875,936.43 |

Zone 138 airport-classified pickup trips recorded approximately $16.20 in additional components per trip.

Airport classification considers both pickup and drop-off zones, while the zone grouping uses pickup zones.

The results are saved in `data/warehouse/cr1_zone_revenue.csv`.

## 6. Revenue Reconciliation

| Measure | Amount |
|---|---:|
| Calculated inclusive revenue | $1,277,371,958.28 |
| Source `total_amount` | $1,276,249,659.94 |
| Difference | $1,122,298.34 |

The calculated component total is approximately $1.12 million higher than the source total.

The source `total_amount` is retained without modification. The difference is documented rather than artificially adjusted.

Further investigation is documented in `docs/revenue_reconciliation.md`.

## 7. Reporting Decisions

- Report fare plus tip separately.
- Report calculated inclusive revenue separately.
- Show additional components as a distinct measure.
- Compare airport and non-airport categories.
- Include zone-level results for operational analysis.
- Preserve the original source `total_amount` for reconciliation.
- Do not interpret additional components as profit, driver earnings or tolls alone.

## 8. Limitations

- Airport classification follows the client-defined zone rule.
- Additional components combine tolls, taxes, extras, fees and surcharges.
- Calculated inclusive revenue may differ from source `total_amount`.
- Zone-level analysis uses pickup zones and the documented trip classification.
- The analysis uses NYC Yellow Taxi records as a proxy dataset for the Kestrel Gate Transfers Phase 1 operations analytics exercise.
- Trip demand does not directly measure vehicle availability or actual fleet utilisation.
