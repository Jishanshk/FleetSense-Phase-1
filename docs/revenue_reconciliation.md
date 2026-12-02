# Revenue Reconciliation Investigation

## 1. Objective

Compare the sum of individual trip fare components against the source `total_amount` field to evaluate revenue metric consistency for FleetSense Phase 1.

## 2. Dataset

- Source: NYC Yellow Taxi 2025
- Records analyzed: 44,186,070 validated clean trips

## 3. Revenue Definitions Compared

### Source Total Amount

The original `total_amount` field provided in the NYC TLC dataset.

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

The discrepancy requires further investigation before the calculated component sum can be treated as a replacement for the source `total_amount`.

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

The original client classification rule remains unchanged: a trip is airport-related when either pickup or drop-off zone belongs to the defined airport zone set.

## 9. Limitations

This investigation identifies inconsistencies but does not establish the root cause of every mismatched trip. No records were modified or removed as part of this investigation.

Further checks may be required against TLC fare calculation conventions and source data documentation.

