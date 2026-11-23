# CR-1 — Revenue with and without tolls/surcharges

**Request:** Report revenue with and without tolls and surcharges, and the difference per zone.

**Implementation:** The metrics module calculates inclusive component revenue and the fare + tip measure excluding tolls and surcharges. Warehouse aggregation and dashboard presentation will be added after the clean pipeline is stable.

**Impact:** Medium effort; requires consistent handling of optional TLC fee fields, zone-level aggregation, validation of arithmetic, and dashboard/report updates.

**Risk:** TLC columns vary by year/month. Missing component fields must be handled transparently, and the revenue definition should be confirmed with the mentor.
