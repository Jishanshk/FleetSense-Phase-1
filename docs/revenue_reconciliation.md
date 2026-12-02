\# Revenue Reconciliation Investigation



\## Objective

Compare the sum of individual trip fare components against the source `total\_amount` field to verify revenue metric consistency for FleetSense Phase 1.



\## Dataset

\- Source: NYC Yellow Taxi 2025

\- Records analyzed: 44,186,070 cleaned trips



\## Revenue Definitions Compared



\### Source Total Amount

The `total\_amount` field provided in the original TLC dataset.



\### Calculated Inclusive Revenue

Calculated by summing the following components, treating NULL values as zero:



\- fare\_amount

\- tip\_amount

\- tolls\_amount

\- extra

\- mta\_tax

\- improvement\_surcharge

\- congestion\_surcharge

\- Airport\_fee

\- cbd\_congestion\_fee



\### Revenue Without Tolls and Surcharges

Defined for CR-1 reporting as:



`fare\_amount + tip\_amount`



This is a reporting convention and is not equivalent to driver net earnings.



\## Reconciliation Results



| Metric | Result |

|---|---:|

| Clean trips analyzed | 44,186,070 |

| Calculated inclusive revenue | \$1,277,371,958.28 |

| Source total\_amount | \$1,276,249,659.94 |

| Fare + tips | \$1,020,978,256.23 |

| Additional components | \$256,393,702.05 |

| Net difference | +$1,122,298.34 |



\## Record-Level Investigation



\- Trips with component calculation differences greater than $0.01: 14,131,548.

\- Largest observed absolute difference: $227.45.

\- Missing source total\_amount records: 0.

\- Negative total\_amount records: 3,355.

\- Zero total\_amount records: 3,777.

\- Zero fare\_amount records: 14,164.

\- Records where fare\_amount exceeds total\_amount: 11,756.



\## Observations



The NULL-safe component calculation does not exactly match the source total\_amount field.



Some individual trips have substantial differences between the component sum and the source total. Missing surcharge fields alone do not explain all observed discrepancies.



The discrepancy requires further investigation before the calculated component sum can be treated as a replacement for the source total\_amount.



\## Reporting Decision



\- Retain the original total\_amount field without modification.

\- Keep calculated component-based revenue as a separate metric.

\- For CR-1, report fare + tips as revenue excluding tolls and surcharges, according to the current reporting convention.

\- Do not silently force calculated revenue to match source total\_amount.

\- Treat the reconciliation difference as a documented data-quality finding.



\## Limitations



This investigation identifies inconsistencies but does not yet establish the root cause of every mismatched trip. No records were modified or removed as part of this investigation.



Further checks may be required against TLC's fare calculation conventions and the source data documentation.

7. **Airport zone lookup verification:** Verified client-defined airport zone IDs `{1, 132, 138}` against the official NYC TLC Taxi Zone Lookup CSV. The corresponding zones are Newark Airport, JFK Airport and LaGuardia Airport. The original client classification rule remains unchanged.
