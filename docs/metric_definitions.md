# FleetSense Metric Definitions

## 1. Trips
Count of trip records that pass the project's data validation checks and are included in the clean dataset.

## 2. Average Fare
Mean of `fare_amount` across valid trip records. This metric represents the average base fare, not total trip revenue.

## 3. Trip Duration
Calculated as the difference between the drop-off timestamp and pickup timestamp, expressed in minutes.

Records with missing or invalid timestamps, or non-positive trip duration, are quarantined.

## 4. Airport Trip Classification
A trip is classified as airport-related when either its pickup zone or drop-off zone belongs to the client-defined airport zone set:

`{1, 132, 138}`

The zone IDs were verified against the NYC TLC Taxi Zone Lookup dataset.

| Zone ID | Airport |
|---|---|
| 1 | Newark Airport (EWR) |
| 132 | JFK Airport |
| 138 | LaGuardia Airport |

All other trips are classified as non-airport trips under this rule.

## 5. Revenue Excluding Additional Components
For CR-1 reporting, the base revenue measure is calculated as:

`fare_amount + tip_amount`

This measure includes fare and tip only. It excludes tolls, taxes, extras, fees and surcharges.

## 6. Calculated Inclusive Revenue
Calculated inclusive revenue is the sum of the available revenue components:

- `fare_amount`
- `tip_amount`
- `tolls_amount`
- `extra`
- `mta_tax`
- `improvement_surcharge`
- `congestion_surcharge`
- `airport_fee`
- `cbd_congestion_fee`

Missing component values are treated as zero for this calculation.

## 7. Additional Revenue Components
The additional components amount is calculated as:

`Calculated inclusive revenue - (fare_amount + tip_amount)`

It represents the combined additional charges, taxes, fees and surcharges included in the calculation. It is not profit, driver earnings or toll revenue alone.

The calculated inclusive amount is analyzed separately from the source `total_amount` field. Differences are documented in the revenue reconciliation analysis.

## 8. Utilisation Proxy
Valid trip counts grouped by pickup zone and hour are used as an operational demand proxy.

This metric indicates trip activity by location and time. It does not measure actual vehicle availability, idle time or fleet utilisation.

## 9. Data Quality Reconciliation
For each processed source file:

`Input records = Clean records + Quarantined records`

