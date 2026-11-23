import pandas as pd
from metrics.definitions import airport_flag

def test_airport_mapping():
    pickup = pd.Series([1, 20, 20, 138, 50])
    dropoff = pd.Series([20, 132, 30, 50, 138])
    assert airport_flag(pickup, dropoff).tolist() == [True, True, False, True, True]
