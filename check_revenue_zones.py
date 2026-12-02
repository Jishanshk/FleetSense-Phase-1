import duckdb

conn = duckdb.connect("data/warehouse/fleetsense.duckdb", read_only=True)

query = """
SELECT
    pickup_zone,
    airport_type,
    COUNT(*) AS trips,

    ROUND(SUM(
        COALESCE(fare_amount, 0) + COALESCE(tip_amount, 0)
    ), 2) AS revenue_without_additional_components,

    ROUND(SUM(
        COALESCE(tolls_amount, 0) +
        COALESCE(extra, 0) +
        COALESCE(mta_tax, 0) +
        COALESCE(improvement_surcharge, 0) +
        COALESCE(congestion_surcharge, 0) +
        COALESCE(Airport_fee, 0) +
        COALESCE(cbd_congestion_fee, 0)
    ), 2) AS additional_components,

    ROUND(SUM(
        COALESCE(fare_amount, 0) +
        COALESCE(tip_amount, 0) +
        COALESCE(tolls_amount, 0) +
        COALESCE(extra, 0) +
        COALESCE(mta_tax, 0) +
        COALESCE(improvement_surcharge, 0) +
        COALESCE(congestion_surcharge, 0) +
        COALESCE(Airport_fee, 0) +
        COALESCE(cbd_congestion_fee, 0)
    ), 2) AS revenue_inclusive,

    ROUND(SUM(
        COALESCE(tolls_amount, 0) +
        COALESCE(extra, 0) +
        COALESCE(mta_tax, 0) +
        COALESCE(improvement_surcharge, 0) +
        COALESCE(congestion_surcharge, 0) +
        COALESCE(Airport_fee, 0) +
        COALESCE(cbd_congestion_fee, 0)
    ) / COUNT(*), 2) AS additional_per_trip

FROM trips
GROUP BY pickup_zone, airport_type
HAVING COUNT(*) >= 10000
ORDER BY additional_components DESC
"""

result = conn.execute(query).fetchdf()
print(result.to_string(index=False))

result.to_csv("data/warehouse/cr1_zone_revenue.csv", index=False)

conn.close()