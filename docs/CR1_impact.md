(.venv) PS C:\Users\A\Downloads\FleetSense_starter> Get-Content .\docs\revenue_reconciliation.md
# Revenue Reconciliation Investigation

## 1. Objective

Compare the sum of individual trip fare components against the source `total_amount` field to evaluate revenue metric consistency for FleetSense Phase 1.

## 2. Dataset

- Source: NYC Yellow Taxi 2025
- Records analyzed: 44,186,070 validated clean trips

## 3. Revenue Definitions Compared

### Source Total Amount

The original `total_amount` field provided in the NYC TLCdataset.

### Calculated Inclusive Revenue

Calculated by summing the following components, treating NULL values as zero:

- `fare_amount`
- `tip_amount`
- `tolls_amount`
- `extra`
- `mta_tax`
- `improvement_surcharge`
- `congestion_surcharge`
- `airport_fee`
- `cbd_congestion_fee`

### Revenue Excluding Additional Components

Defined for CR-1 reporting as:

`fare_amount + tip_amount`

This is a reporting convention and is not equivalent to driver net earnings.

## 4. Reconciliation Results

| Metric | Result |
|---|---:|
| Clean trips analyzed | 44,186,070 |
| Calculated inclusive revenue | $1,277,371,958.28 |
| Source `total_amount` | $1,276,249,659.94 |
| Fare + tips | $1,020,978,256.23 |
| Additional components | $256,393,702.05 |
| Net difference | +$1,122,298.34 |

The calculated inclusive revenue is approximately $1.12 million higher than the source `total_amount`.

## 5. Record-Level Investigation

The record-level comparison identified:

- Trips with component calculation differences greater than $0.01: 14,131,548.
- Largest observed absolute difference: $227.45.
- Missing source `total_amount` records: 0.
- Negative `total_amount` records: 3,355.
- Zero `total_amount` records: 3,777.
- Zero `fare_amount` records: 14,164.
- Records where `fare_amount` exceeds `total_amount`: 11,756.

## 6. Observations

The NULL-safe component calculation does not exactly match the source `total_amount` field.

Some individual trips have substantial differences between the component sum and the source total. Missing surcharge fields alone do not explain all observed discrepancies.

The discrepancy requires further investigation before thecalculated component sum can be treated as a replacement for the source `total_amount`.

## 7. Reporting Decision

- Retain the original `total_amount` field without modification.
- Keep calculated component-based revenue as a separate metric.
- For CR-1, report fare plus tips as revenue excluding additional components, according to the current reporting convention.
- Do not silently force calculated revenue to match source `total_amount`.
- Treat the reconciliation difference as a documented data-quality finding.

## 8. Airport Zone Lookup Verification

The client-defined airport zone IDs `{1, 132, 138}` were verified against the official NYC TLC Taxi Zone Lookup dataset.

| Zone ID | Verified zone |
|---|---|
| 1 | Newark Airport (EWR) |
| 132 | JFK Airport |
| 138 | LaGuardia Airport |

The original client classification rule remains unchanged: a trip is airport-related when either pickup or drop-offzone belongs to the defined airport zone set.

## 9. Limitations

This investigation identifies inconsistencies but does not establish the root cause of every mismatched trip. No records were modified or removed as part of this investigation.

Further checks may be required against TLC fare calculation conventions and source data documentation.
(.venv) PS qC:\Users\A\Downloads\FleetSense_starter> # CR-1 - Revenue with and without Additional Components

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
