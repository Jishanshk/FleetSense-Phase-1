"""Central metric definitions and CR-1 revenue component logic."""
import pandas as pd

AIRPORT_ZONE_IDS = {1, 132, 138}

def airport_flag(pickup_zone, dropoff_zone):
    return pickup_zone.isin(AIRPORT_ZONE_IDS) | dropoff_zone.isin(AIRPORT_ZONE_IDS)

def add_revenue_metrics(df):
    """Add inclusive revenue and revenue excluding tolls/surcharges.

    Revenue inclusive: fare, tip, tolls, extra, taxes, improvement surcharge,
    congestion surcharge, airport fee, and CBD congestion fee when available.
    Excluding tolls/surcharges removes tolls, extras, taxes and surcharge/fee
    columns from this defined revenue measure, leaving fare + tip.
    This definition is a reporting convention, not driver net earnings.
    """
    df = df.copy()
    def numeric_sum(columns):
        present = [c for c in columns if c in df.columns]
        if not present:
            return pd.Series(0.0, index=df.index)
        return df[present].apply(pd.to_numeric, errors="coerce").fillna(0).sum(axis=1)
    base = numeric_sum(["fare_amount", "tip_amount"])
    additions = numeric_sum([
        "tolls_amount", "extra", "mta_tax", "improvement_surcharge",
        "congestion_surcharge", "airport_fee", "cbd_congestion_fee"
    ])
    df["revenue_inclusive"] = base + additions
    df["revenue_excluding_tolls_surcharges"] = base
    df["revenue_difference"] = additions
    return df
