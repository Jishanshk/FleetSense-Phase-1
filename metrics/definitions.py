"""Central metric definitions and CR-1 revenue component logic."""

import pandas as pd

AIRPORT_ZONE_IDS = {1, 132, 138}


def airport_flag(pickup_zone, dropoff_zone):
    return pickup_zone.isin(AIRPORT_ZONE_IDS) | dropoff_zone.isin(AIRPORT_ZONE_IDS)


def add_revenue_metrics(df):
    """Calculate revenue excluding and including additional components."""
    df = df.copy()

    def numeric_sum(columns):
        present = [c for c in columns if c in df.columns]
        if not present:
            return pd.Series(0.0, index=df.index)

        return (
            df[present]
            .apply(pd.to_numeric, errors="coerce")
            .fillna(0)
            .sum(axis=1)
        )

    base = numeric_sum(["fare_amount", "tip_amount"])

    additions = numeric_sum([
        "tolls_amount",
        "extra",
        "mta_tax",
        "improvement_surcharge",
        "congestion_surcharge",
        "Airport_fee",
        "cbd_congestion_fee",
    ])

    df["revenue_excluding_tolls_surcharges"] = base
    df["revenue_difference"] = additions
    df["revenue_inclusive"] = base + additions

    return df