# Metric Definitions (Draft)

- **Trips:** Count of records passing validation.
- **Average fare:** Mean of `fare_amount` over valid trip records.
- **Duration:** Drop-off timestamp minus pickup timestamp, in minutes; durations <= 0 are quarantined.
- **Airport trip:** Pickup OR dropoff zone ID is one of `{1, 132, 138}`. This follows the client-provided rule; IDs are centrally defined and tested.
- **Revenue inclusive:** `fare_amount + tip_amount + tolls_amount + extra + mta_tax + improvement_surcharge + congestion_surcharge + airport_fee + cbd_congestion_fee`, using available columns and treating null component values as zero.
- **Revenue excluding tolls/surcharges (CR-1 reporting convention):** `fare_amount + tip_amount`. Inclusive difference is the additive toll, tax, extra and surcharge/fee components listed above. This is a reporting definition, not driver net earnings.
- **Utilisation proxy:** Valid trips per zone and hour (does not measure vehicle availability or actual fleet utilisation).

Definitions will be refined against data availability and client interpretation.
