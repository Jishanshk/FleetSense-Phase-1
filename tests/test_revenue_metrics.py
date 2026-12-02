import pandas as pd
from metrics.definitions import add_revenue_metrics


def test_cr1_revenue_calculation():
    df = pd.DataFrame({
        "fare_amount": [100.0],
        "tip_amount": [20.0],
        "tolls_amount": [10.0],
        "extra": [5.0],
        "mta_tax": [2.0],
        "improvement_surcharge": [1.0],
        "congestion_surcharge": [3.0],
        "Airport_fee": [4.0],
        "cbd_congestion_fee": [5.0],
    })

    result = add_revenue_metrics(df)

    assert result.loc[0, "revenue_excluding_tolls_surcharges"] == 120.0
    assert result.loc[0, "revenue_difference"] == 30.0
    assert result.loc[0, "revenue_inclusive"] == 150.0


def test_cr1_missing_components_are_zero():
    df = pd.DataFrame({
        "fare_amount": [100.0],
        "tip_amount": [None],
        "tolls_amount": [None],
    })

    result = add_revenue_metrics(df)

    assert result.loc[0, "revenue_excluding_tolls_surcharges"] == 100.0
    assert result.loc[0, "revenue_difference"] == 0.0
    assert result.loc[0, "revenue_inclusive"] == 100.0