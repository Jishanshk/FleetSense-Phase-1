import duckdb

conn = duckdb.connect("data/warehouse/fleetsense.duckdb", read_only=True)

query = """
SELECT
    airport_type,
    COUNT(*) AS trips,

    ROUND(
        SUM(COALESCE(fare_amount, 0) + COALESCE(tip_amount, 0)),
        2
    ) AS revenue_without_tolls_surcharges,

    ROUND(
        SUM(
            COALESCE(tolls_amount, 0) +
            COALESCE(extra, 0) +
            COALESCE(mta_tax, 0) +
            COALESCE(improvement_surcharge, 0) +
            COALESCE(congestion_surcharge, 0) +
            COALESCE(Airport_fee, 0) +
            COALESCE(cbd_congestion_fee, 0)
        ),
        2
    ) AS additional_components,

    ROUND(
        SUM(
            COALESCE(tolls_amount, 0) +
            COALESCE(extra, 0) +
            COALESCE(mta_tax, 0) +
            COALESCE(improvement_surcharge, 0) +
            COALESCE(congestion_surcharge, 0) +
            COALESCE(Airport_fee, 0) +
            COALESCE(cbd_congestion_fee, 0)
        ) / COUNT(*),
        2
    ) AS additional_per_trip

FROM trips
GROUP BY airport_type
ORDER BY airport_type
"""

print(conn.execute(query).fetchdf().to_string(index=False))

conn.close()